"""D2 — 카메라 차례를 기다리는 동안 쓸 연습용 영상을 만든다. 실제 카메라 영상이 아니다.

실행: cd code/D2 한 뒤 python 0_make_sample.py   (다른 폴더에서 실행하면 그 폴더에 captures가 따로 생기므로 막는다)
결과: captures/floor_depth.tiff, captures/scene_color.png, captures/scene_depth.tiff
      (1_capture_pair.py와 같은 이름이다. 실제 영상을 찍기 전에 captures/floor_depth.tiff를 지운다.
       남아 있으면 1_capture_pair.py가 바닥을 새로 찍지 않고 이 연습 바닥을 그대로 쓴다)
"""

from pathlib import Path

import cv2
import numpy as np

SAVE_DIR = Path("captures")
PRACTICE_MARK = SAVE_DIR / "floor_is_practice.txt"  # 1_capture_pair.py가 연습 바닥인지 알아보는 표시
H, W = 1024, 1280  # Mech-Eye NANO-GL 영상 크기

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

    floor_shot = (floor + rng.normal(0, 0.3, (H, W))).astype(np.float32)
    scene = (floor - height + rng.normal(0, 0.3, (H, W))).astype(np.float32)

    # 빈 픽셀: 물체 오른쪽 그림자 띠와 흩어진 점
    on_object = (height > 0).astype(np.uint8)
    shifted = np.roll(on_object, 8, axis=1)
    scene[(shifted > 0) & (on_object == 0)] = np.nan
    for shot in (floor_shot, scene):
        holes = rng.integers(0, H * W, 3000)
        shot.flat[holes] = np.nan

    SAVE_DIR.mkdir(exist_ok=True)
    cv2.imwrite(str(SAVE_DIR / "floor_depth.tiff"), floor_shot)
    cv2.imwrite(str(SAVE_DIR / "scene_depth.tiff"), scene)
    cv2.imwrite(str(SAVE_DIR / "scene_color.png"), color)
    PRACTICE_MARK.write_text("floor_depth.tiff는 0_make_sample.py가 만든 연습 바닥이다\n", encoding="utf-8")
    print("연습용 영상 저장:", SAVE_DIR.resolve())


if __name__ == "__main__":
    main()
