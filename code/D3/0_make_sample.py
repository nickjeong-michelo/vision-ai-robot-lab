"""D3 — 카메라 차례를 기다리는 동안 쓸 연습용 사진을 만든다. 실제 카메라 영상이 아니다.

물체 3종(상자, 원통, 판)을 사진마다 다른 자리·각도로 놓은 사진 8장을 만든다.
- 6번 사진: 상자와 판이 맞붙어 있다 (덩어리 하나로 잡힌다)
- 7번 사진: 상자 하나가 화면 왼쪽 가장자리에 잘려 있다
- 사진마다 상자·원통 색을 흐리게 칠한 종이 조각 5장이 바닥에 붙어 있다. 높이가 없어 depth로는 덩어리가 안 되지만 컬러로는 물체처럼 보인다
  (D4 연습에서 모델이 이 종이를 낮은 점수로 찾아, SCORE_MIN을 바꾸면 잘못 찾는 수가 달라진다)
실행: python 0_make_sample.py
결과: captures/sample/floor_depth.tiff, captures/sample/color_000.png ~ color_007.png, captures/sample/depth_000.tiff ~ depth_007.tiff
연습: python 2_crop_blobs.py sample → python 3_label_blobs.py sample → python 4_review_labels.py sample (연습 덩어리, 라벨, 점검 그림도 captures/sample 폴더 안에 만든다)
학습까지: code/D4에서 python 1_export_dataset.py sample → python 2_train_maskrcnn.py sample → python 3_evaluate.py sample (이 라벨을 읽고 결과는 code/D4/sample 폴더에 만든다)
- 연습 사진은 captures/sample 폴더에만 만든다. 1_capture_shots.py로 실제로 찍은 captures의 사진과 blobs, labels, excluded, review 폴더는 건드리지 않는다. 실제로 찍은 뒤에 실행해도 된다.
- submit.py는 captures 폴더의 사진과 code/D3의 blobs, labels, excluded, review만 읽으므로 captures/sample은 제출물로 세지 않는다.
"""

from pathlib import Path

import cv2
import numpy as np

SAVE_DIR = Path("captures/sample")
H, W = 1024, 1280  # Mech-Eye NANO-GL 영상 크기
SHOTS = 8
PER_KIND = 2  # 사진 한 장에 종류마다 놓는 개수
MIN_GAP = 300  # px. 무작위로 놓는 물체 중심끼리 이만큼 떨어뜨린다 (가장 긴 판 대각선 272 px보다 크게)

# 이름: (모양, (가로, 세로) px, 높이 mm, 색 BGR)
KINDS = {
    "상자": ("rect", (200, 130), 30.0, (40, 40, 190)),
    "원통": ("circle", (150, 150), 45.0, (190, 120, 40)),
    "판": ("rect", (260, 80), 12.0, (60, 160, 60)),
}
DECOYS = [("상자", 0.3), ("원통", 0.3), ("상자", 0.35), ("상자", 0.4), ("상자", 0.45)]  # 종이 조각: (닮은 물체, 색을 바닥 회색 170으로 섞는 비율)
DECOY_GAP = 200  # px. 종이 조각 중심을 물체·다른 조각 중심과 이만큼 떨어뜨린다
# 일부러 넣는 경우: 사진 번호: [(이름, 중심, 각도)]
FIXED = {
    6: [("상자", (300, 300), 0), ("판", (530, 300), 0)],  # 상자 오른쪽 끝(x=400)에 판 왼쪽 끝이 닿는다
    7: [("상자", (40, 500), 0)],  # 왼쪽 60 px가 화면 밖
}


def place(rng: np.random.Generator, taken: list[tuple[float, float]]) -> tuple[float, float]:
    """이미 놓은 물체와 MIN_GAP 넘게 떨어진 중심을 고른다."""
    while True:
        c = (float(rng.uniform(170, W - 170)), float(rng.uniform(170, H - 170)))
        if all(np.hypot(c[0] - t[0], c[1] - t[1]) > MIN_GAP for t in taken):
            return c


def draw(height: np.ndarray, color: np.ndarray, name: str, center, angle: float, shade: int) -> None:
    shape, size, h, bgr = KINDS[name]
    bgr = tuple(int(np.clip(c + shade, 0, 255)) for c in bgr)
    if shape == "circle":
        c = (round(center[0]), round(center[1]))
        cv2.circle(height, c, size[0] // 2, h, -1)
        cv2.circle(color, c, size[0] // 2, bgr, -1)
    else:
        corners = cv2.boxPoints((center, size, angle)).astype(np.int32)
        cv2.fillPoly(height, [corners], h)
        cv2.fillPoly(color, [corners], bgr)


def add_decoys(rng: np.random.Generator, color: np.ndarray, taken: list[tuple[float, float]]) -> None:
    """높이 없는 종이 조각을 컬러에만 칠한다. 자리를 못 찾으면 그 조각은 건너뛴다."""
    for name, mix in DECOYS:
        shape, size, _, bgr = KINDS[name]
        bgr = tuple(int(c * (1 - mix) + 170 * mix) for c in bgr)
        for _ in range(500):
            center = (float(rng.uniform(120, W - 120)), float(rng.uniform(120, H - 120)))
            if all(np.hypot(center[0] - t[0], center[1] - t[1]) > DECOY_GAP for t in taken):
                break
        else:
            continue
        taken.append(center)
        scale = float(rng.uniform(0.6, 1.0))
        if shape == "circle":
            cv2.circle(color, (round(center[0]), round(center[1])), int(size[0] * scale) // 2, bgr, -1)
        else:
            corners = cv2.boxPoints((center, (size[0] * scale, size[1] * scale), float(rng.uniform(-90, 90)))).astype(np.int32)
            cv2.fillPoly(color, [corners], bgr)


def main() -> None:
    rng = np.random.default_rng(0)
    rng_decoy = np.random.default_rng(1)  # 종이 조각은 따로 뽑아 물체 자리는 종이가 없을 때와 같게 둔다
    u = np.arange(W, dtype=np.float32)[None, :]
    v = np.arange(H, dtype=np.float32)[:, None]
    floor = 560.0 + 0.04 * u + 0.02 * v  # 카메라가 기울어 바닥 depth가 픽셀마다 다르다

    SAVE_DIR.mkdir(parents=True, exist_ok=True)
    floor_shot = (floor + rng.normal(0, 0.3, (H, W))).astype(np.float32)
    floor_shot.flat[rng.integers(0, H * W, 3000)] = np.nan
    cv2.imwrite(str(SAVE_DIR / "floor_depth.tiff"), floor_shot)

    for i in range(SHOTS):
        color = np.full((H, W, 3), 170, np.uint8)
        height = np.zeros((H, W), np.float32)
        fixed = FIXED.get(i, [])
        taken = [c for _, c, _ in fixed]
        for name, center, angle in fixed:
            draw(height, color, name, center, angle, int(rng.integers(-15, 16)))
        count = {name: sum(1 for n, _, _ in fixed if n == name) for name in KINDS}
        for name in KINDS:
            for _ in range(PER_KIND - count[name]):
                center = place(rng, taken)
                taken.append(center)
                draw(height, color, name, center, float(rng.uniform(-90, 90)), int(rng.integers(-15, 16)))
        add_decoys(rng_decoy, color, taken)

        scene = (floor - height + rng.normal(0, 0.3, (H, W))).astype(np.float32)
        on_object = (height > 0).astype(np.uint8)
        shadow = (np.roll(on_object, 8, axis=1) > 0) & (on_object == 0)  # 물체 오른쪽 그림자 띠
        scene[shadow] = np.nan
        scene.flat[rng.integers(0, H * W, 3000)] = np.nan
        cv2.imwrite(str(SAVE_DIR / f"color_{i:03d}.png"), color)
        cv2.imwrite(str(SAVE_DIR / f"depth_{i:03d}.tiff"), scene)
    print(f"연습용 사진 {SHOTS}장 저장:", SAVE_DIR.resolve())
    print("실습 3 연습: python 2_crop_blobs.py sample / 실습 4 연습: python 3_label_blobs.py sample / 실습 5 연습: python 4_review_labels.py sample")


if __name__ == "__main__":
    main()
