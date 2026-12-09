"""D1 — 카메라 차례를 기다리는 동안 쓸 연습용 영상을 만든다. 실제 카메라 영상이 아니다.

실행: python 0_make_sample.py
결과: captures/color.png, captures/depth.tiff, captures/capture.json (3_depth_click.py 연습용, 물체 이름 sample)
      captures/sample/depth_000.tiff ~ depth_004.tiff (5_jitter_map.py 연습용: python 5_jitter_map.py sample)
- color.png, depth.tiff, capture.json은 2_capture.py와 같은 이름이다. 2_capture.py로 실제로 찍으면 덮어쓴다.
  반대로 실제로 찍은 사진이 있으면 이 파일은 덮어쓰지 않고 멈춘다.
- capture_log.csv에는 쓰지 않는다. submit.py는 연습용 영상을 제출물로 세지 않는다.
"""

import json
from pathlib import Path

import cv2
import numpy as np

SAVE_DIR = Path("captures")
H, W = 1024, 1280  # Mech-Eye NANO-GL 영상 크기
FRAMES = 5

# (중심 (u, v), (가로, 세로) px, 각도°, 높이 mm, 색 BGR)
OBJECTS = [
    ((420, 380), (300, 200), 15, 60.0, (60, 60, 200)),  # 상자
    ((880, 620), (220, 220), 0, 25.0, (190, 190, 190)),  # 금속 (윗면 일부가 빈다)
]


def main() -> None:
    rng = np.random.default_rng(0)
    u = np.arange(W, dtype=np.float32)[None, :]
    v = np.arange(H, dtype=np.float32)[:, None]
    floor = 480.0 + 0.02 * u + 0.01 * v  # 카메라가 조금 기울어 바닥 depth가 픽셀마다 다르다 (480~516 mm)

    color = np.full((H, W, 3), 150, np.uint8)
    height = np.zeros((H, W), np.float32)
    for center, size, angle, h, bgr in OBJECTS:
        corners = cv2.boxPoints((center, size, angle)).astype(np.int32)
        cv2.fillPoly(height, [corners], h)
        cv2.fillPoly(color, [corners], bgr)
    depth = floor - height

    # 빈 픽셀: 물체 오른쪽 그림자 띠, 금속 윗면의 반짝이는 곳
    on_object = (height > 0).astype(np.uint8)
    shadow = (np.roll(on_object, 10, axis=1) > 0) & (on_object == 0)
    glare = np.zeros((H, W), np.uint8)
    cv2.circle(glare, (880, 620), 40, 1, -1)
    empty = shadow | (glare > 0)

    # 노이즈: 윗면 0.3 mm, 물체 가장자리 2 mm
    edge = cv2.dilate(cv2.Canny(on_object * 255, 50, 150), np.ones((7, 7), np.uint8)) > 0
    sigma = np.where(edge, 2.0, 0.3).astype(np.float32)

    def shot() -> np.ndarray:
        d = (depth + rng.normal(0, 1, (H, W)) * sigma).astype(np.float32)
        d[empty] = np.nan
        d.flat[rng.integers(0, H * W, 3000)] = np.nan  # 흩어진 빈 픽셀
        return d

    if not Path("0_make_sample.py").exists():
        raise SystemExit("터미널이 code/D1 폴더가 아닙니다. cd code/D1로 옮긴 뒤 다시 실행하세요.")
    last = SAVE_DIR / "capture.json"
    if last.exists() and json.loads(last.read_text(encoding="utf-8")).get("name") != "sample":
        raise SystemExit("captures/color.png, depth.tiff는 2_capture.py로 실제로 찍은 사진이라 덮어쓰지 않습니다. "
                         "실습 2 연습은 지금 사진으로 python 3_depth_click.py, "
                         "실습 3 연습은 python 4_capture_series.py 5 exp_a로 실제로 찍어 합니다.")
    SAVE_DIR.mkdir(exist_ok=True)
    cv2.imwrite(str(SAVE_DIR / "color.png"), color)
    cv2.imwrite(str(SAVE_DIR / "depth.tiff"), shot())
    (SAVE_DIR / "capture.json").write_text('{"name": "sample", "shot": "sample"}', encoding="utf-8")

    series_dir = SAVE_DIR / "sample"
    series_dir.mkdir(exist_ok=True)
    for i in range(FRAMES):
        cv2.imwrite(str(series_dir / f"depth_{i:03d}.tiff"), shot())
    print("연습용 영상 저장:", SAVE_DIR.resolve())
    print("실습 2 연습: python 3_depth_click.py / 실습 3 연습: python 5_jitter_map.py sample")


if __name__ == "__main__":
    main()
