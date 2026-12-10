"""D5 — 카메라 차례를 기다리는 동안 쓸 연습용 장면을 만든다. 실제 카메라 영상이 아니다.

D3 연습 사진과 같은 물체 3종(상자, 원통, 판)을 종류마다 2개씩 떨어뜨려 섞어 놓은 장면 한 장을 만든다.
D3 0_make_sample.py의 물체 모양·색을 그대로 쓴다(code/D5가 code/D3 옆에 있어야 한다).
실행: python 0_make_sample.py      연습 장면 0번
      python 0_make_sample.py 3    연습 장면 3번 (번호마다 물체 자리·각도가 다르다)
결과: captures/sample/floor_depth.tiff, captures/sample/scene_color.png, captures/sample/scene_depth.tiff
연습: python 2_pick_target.py sample → python 3_check_with_depth.py sample (연습 결과도 captures/sample 폴더 안에 쓴다. D6 python 2_to_base.py sample, D8 python 2_run_all.py 번호가 이 장면을 읽는다)
- 연습 장면은 captures/sample 폴더에만 만든다. 1_capture_scene.py로 실제로 찍은 captures의 floor_depth.tiff, scene_color.png, scene_depth.tiff와 target.json, runs.csv는 건드리지 않는다. 실제로 찍은 뒤에 실행해도 된다.
- submit.py는 captures 폴더의 파일과 code/D5의 결과 파일만 읽으므로 captures/sample은 제출물로 세지 않는다.
"""

import importlib.util
import sys
from pathlib import Path

import cv2
import numpy as np

SAVE_DIR = Path("captures/sample")

# D3 0_make_sample.py를 이름을 바꿔 읽는다. 이 파일과 이름이 같아 import make_sample로는 이 파일이 읽힌다.
D3_SAMPLE = Path("../D3/0_make_sample.py")
if not D3_SAMPLE.exists():
    raise SystemExit("../D3/0_make_sample.py가 없습니다. code/D5를 code/D3 옆에 두세요.")
_spec = importlib.util.spec_from_file_location("d3_sample", D3_SAMPLE)
if _spec is None or _spec.loader is None:
    raise SystemExit("../D3/0_make_sample.py를 읽을 수 없습니다.")
D3 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(D3)
H, W, KINDS, PER_KIND = D3.H, D3.W, D3.KINDS, D3.PER_KIND


def make_scene(seed: int, names: tuple[str, ...] = tuple(KINDS)) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(바닥 depth, 장면 컬러, 장면 depth). names에 있는 종류만 PER_KIND개씩 놓는다."""
    rng = np.random.default_rng(100 + seed)  # D3 연습 사진(시드 0)과 다른 물체 자리
    u = np.arange(W, dtype=np.float32)[None, :]
    v = np.arange(H, dtype=np.float32)[:, None]
    floor = 560.0 + 0.04 * u + 0.02 * v  # D3 연습 사진과 같은 기울어진 바닥
    floor_shot = (floor + rng.normal(0, 0.3, (H, W))).astype(np.float32)
    floor_shot.flat[rng.integers(0, H * W, 3000)] = np.nan

    color = np.full((H, W, 3), 170, np.uint8)
    height = np.zeros((H, W), np.float32)
    taken: list[tuple[float, float]] = []
    for name in names:
        for _ in range(PER_KIND):
            center = D3.place(rng, taken)
            taken.append(center)
            D3.draw(height, color, name, center, float(rng.uniform(-90, 90)), int(rng.integers(-15, 16)))

    scene = (floor - height + rng.normal(0, 0.3, (H, W))).astype(np.float32)
    on_object = (height > 0).astype(np.uint8)
    shadow = (np.roll(on_object, 8, axis=1) > 0) & (on_object == 0)  # 물체 오른쪽 그림자 띠: depth 없음
    scene[shadow] = np.nan
    scene.flat[rng.integers(0, H * W, 3000)] = np.nan  # 빈 픽셀
    return floor_shot, color, scene


def main() -> None:
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    if seed < 0:
        raise SystemExit("연습 장면 번호는 0 이상의 정수다. 예: python 0_make_sample.py 1")
    floor, color, depth = make_scene(seed)
    SAVE_DIR.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(SAVE_DIR / "floor_depth.tiff"), floor)
    cv2.imwrite(str(SAVE_DIR / "scene_color.png"), color)
    cv2.imwrite(str(SAVE_DIR / "scene_depth.tiff"), depth)
    print(f"연습용 장면 {seed}번 저장:", SAVE_DIR.resolve())


if __name__ == "__main__":
    main()
