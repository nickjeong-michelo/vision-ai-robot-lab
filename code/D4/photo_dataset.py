"""D4 — 1_export_dataset.py가 만든 dataset 폴더를 읽는다. 2_train_maskrcnn.py와 3_evaluate.py가 같이 쓴다.

dataset 폴더:
  s000.npz      사진 한 장 — color(BGR, uint8), masks(물체 수 × 세로 × 가로, 물체 1·나머지 0), labels(물체마다 클래스 번호)
  classes.json  클래스 번호와 이름 (D3 labels 폴더 이름에서 읽은 것)
  split.json    학습용(train)·검증용(val) 사진 이름
  export_report.json  뺀 사진과 이유, 클래스별 개수 (읽지 않는다. 제출 파일)
"""

import json
from pathlib import Path

import numpy as np

DATA_DIR = Path("dataset")


def load_classes() -> dict[int, str]:
    """클래스 번호 → 이름."""
    raw = json.loads((DATA_DIR / "classes.json").read_text(encoding="utf-8"))
    return {int(k): name for k, name in raw.items()}


def load_split() -> dict[str, list[str]]:
    """{"train": [사진 이름...], "val": [사진 이름...]}."""
    return json.loads((DATA_DIR / "split.json").read_text(encoding="utf-8"))


def load_photo(shot: str) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """사진 한 장의 (컬러, 물체 마스크들, 클래스 번호들)."""
    with np.load(DATA_DIR / f"{shot}.npz") as data:
        return data["color"], data["masks"], data["labels"]


def mask_box(mask: np.ndarray) -> list[float]:
    """마스크를 감싸는 상자 [x0, y0, x1, y1] (px). Mask R-CNN은 마스크와 함께 상자도 정답으로 받는다."""
    ys, xs = np.nonzero(mask)
    return [float(xs.min()), float(ys.min()), float(xs.max() + 1), float(ys.max() + 1)]
