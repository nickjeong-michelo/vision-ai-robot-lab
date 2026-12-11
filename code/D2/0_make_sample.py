"""D2 — 카메라 차례를 기다리는 동안 쓸 연습용 영상을 만든다. 실제 카메라 영상이 아니다.

실행: cd code/D2 한 뒤 python 0_make_sample.py   (다른 폴더에서 실행하면 그 폴더에 captures가 따로 생기므로 막는다)
결과: captures/sample/floor_depth.tiff, scene_color.png, scene_depth.tiff, camera_setting.json
연습: python 2_height_map.py sample, python 3_find_objects.py sample (연습 결과도 captures/sample 폴더에 쓴다)
- 연습 영상은 captures/sample 폴더에만 만든다. 1_capture_pair.py로 실제로 찍은 captures/floor_depth.tiff, scene_color.png, scene_depth.tiff는 건드리지 않는다. 실제로 찍은 뒤에 실행해도 된다.
- submit.py는 captures 폴더의 파일만 읽으므로 captures/sample은 제출물로 세지 않는다.
"""

import json
from pathlib import Path

import cv2
import numpy as np

SAVE_DIR = Path("captures/sample")
H, W = 1024, 1280  # Mech-Eye NANO-GL 영상 크기
SIGMA_MM = 0.3  # depth 픽셀마다 더하는 노이즈의 표준편차(mm). 바닥 사진과 장면 사진에 따로 더한다

# (중심 (u, v), (가로, 세로) px, 각도°, 높이 mm, 색 BGR)
OBJECTS = [
    ((400, 350), (260, 140), 30, 25.0, (40, 40, 200)),
    ((880, 600), (220, 140), 0, 40.0, (200, 120, 40)),
    ((480, 760), (300, 90), -60, 15.0, (40, 160, 40)),
]


def main() -> None:
    if not Path("2_height_map.py").exists():
        raise SystemExit("code/D2 폴더에서 실행하세요. 터미널에서 cd code/D2 한 뒤 python 0_make_sample.py를 다시 실행합니다.")
    rng = np.random.default_rng(0)
    u = np.arange(W, dtype=np.float32)[None, :]
    v = np.arange(H, dtype=np.float32)[:, None]
    floor = 560.0 + 0.04 * u + 0.02 * v  # 카메라가 기울어 바닥 depth가 픽셀마다 다르다 (560~632 mm)

    color = np.full((H, W, 3), 170, np.uint8)
    height = np.zeros((H, W), np.float32)
    for center, size, angle, h, bgr in OBJECTS:
        corners = cv2.boxPoints((center, size, angle)).astype(np.int32)
        cv2.fillPoly(height, [corners], h)
        cv2.fillPoly(color, [corners], bgr)

    floor_shot = (floor + rng.normal(0, SIGMA_MM, (H, W))).astype(np.float32)
    scene = (floor - height + rng.normal(0, SIGMA_MM, (H, W))).astype(np.float32)

    # 빈 픽셀: 물체 오른쪽 그림자 띠와 흩어진 점
    on_object = (height > 0).astype(np.uint8)
    shifted = np.roll(on_object, 8, axis=1)
    scene[(shifted > 0) & (on_object == 0)] = np.nan
    for shot in (floor_shot, scene):
        holes = rng.integers(0, H * W, 3000)
        shot.flat[holes] = np.nan

    SAVE_DIR.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(SAVE_DIR / "floor_depth.tiff"), floor_shot)
    cv2.imwrite(str(SAVE_DIR / "scene_depth.tiff"), scene)
    cv2.imwrite(str(SAVE_DIR / "scene_color.png"), color)
    # 실제 촬영에서는 1_capture_pair.py가 D1 폴더의 jitter.json으로 만드는 파일이다. 연습에서는 위 SIGMA_MM을 D1 노이즈 자리에 넣는다
    setting = {"source": "연습: 0_make_sample.py의 SIGMA_MM", "exposure_ms": None, "surface_smoothing": None,
               "sigma_mm": SIGMA_MM, "d1_jitter": None}
    (SAVE_DIR / "camera_setting.json").write_text(json.dumps(setting, indent=2, ensure_ascii=False), encoding="utf-8")
    print("연습용 영상 저장:", SAVE_DIR.resolve())
    print("실습 2 연습: python 2_height_map.py sample / 실습 3 연습: python 3_find_objects.py sample")


if __name__ == "__main__":
    main()
