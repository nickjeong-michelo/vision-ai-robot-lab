"""D4 — 1_export_dataset.py가 만든 dataset 폴더를 읽는다. 2_train_maskrcnn.py와 3_evaluate.py가 같이 쓴다.

dataset 폴더:
  s000.npz      사진 한 장 — color(BGR, uint8), masks(물체 수 × 세로 × 가로, 물체 1·나머지 0), labels(물체마다 클래스 번호)
  classes.json  클래스 번호와 이름 (D3 labels 폴더 이름에서 읽은 것)
  split.json    학습용(train)·검증용(val) 사진 이름
  export_report.json  뺀 사진과 이유, 클래스별 개수 (읽지 않는다. 제출 파일)

연습(명령 끝에 sample): dataset, model.pt, train_log.csv, results를 모두 sample 폴더 안에 만들고 읽는다. 실제 파일은 건드리지 않는다.
"""

import json
import sys
from pathlib import Path

import numpy as np

PRACTICE = "sample" in sys.argv[1:]  # D3 연습 라벨로 연습: 실제 dataset, model.pt, train_log.csv, results는 건드리지 않는다. 2_train_maskrcnn.py의 --cpu와 같이 줘도 sample을 놓치지 않게 자리를 따지지 않는다
WORK_DIR = Path("sample") if PRACTICE else Path(".")  # dataset, model.pt, train_log.csv, results가 있는 곳
DATA_DIR = WORK_DIR / "dataset"


def read_json(name: str):
    """dataset 폴더의 json 파일을 읽는다. 없으면 어떻게 만드는지 알려 주고 멈춘다."""
    path = DATA_DIR / name
    if not path.exists():
        raise SystemExit(
            f"{path.as_posix()}이 없습니다. code/D4 폴더에서 python 1_export_dataset.py{' sample을' if PRACTICE else '를'} 먼저 실행하세요. "
            "예비 model.pt를 받았어도 이 단계는 필요합니다."
        )
    return json.loads(path.read_text(encoding="utf-8"))


def load_classes() -> dict[int, str]:
    """클래스 번호 → 이름."""
    return {int(k): name for k, name in read_json("classes.json").items()}


def load_split() -> dict[str, list[str]]:
    """{"train": [사진 이름...], "val": [사진 이름...]}."""
    return read_json("split.json")


def load_photo(shot: str) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """사진 한 장의 (컬러, 물체 마스크들, 클래스 번호들)."""
    with np.load(DATA_DIR / f"{shot}.npz") as data:
        return data["color"], data["masks"], data["labels"]


def mask_box(mask: np.ndarray) -> list[float]:
    """마스크를 감싸는 상자 [x0, y0, x1, y1] (px). Mask R-CNN은 마스크와 함께 상자도 정답으로 받는다."""
    ys, xs = np.nonzero(mask)
    return [float(xs.min()), float(ys.min()), float(xs.max() + 1), float(ys.max() + 1)]
