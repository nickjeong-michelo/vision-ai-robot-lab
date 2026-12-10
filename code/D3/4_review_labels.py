"""D3 실습 5 — 클래스마다 덩어리를 한 장에 모아 review 폴더에 그림으로 저장한다.

실행: python 4_review_labels.py
연습: python 4_review_labels.py sample   (captures/sample/labels, excluded를 읽고 그림을 captures/sample/review에 저장한다)
결과: review/1_이름.png, review/2_이름.png, ..., review/excluded.png
한 장에 다른 물체가 섞여 있으면 라벨이 틀린 것이다. 칸 아래 파일 이름을 보고,
그 npz 파일을 맞는 labels 폴더(또는 excluded)로 옮긴 뒤 다시 실행한다.
파일 이름이 빨간 칸은 화면 가장자리에 닿은 덩어리다.
"""

import sys
from pathlib import Path

import cv2
import numpy as np

PRACTICE = len(sys.argv) > 1 and sys.argv[1] == "sample"  # 카메라 없이 연습: 실제 labels, excluded, review는 건드리지 않는다
WORK_DIR = Path("captures/sample") if PRACTICE else Path(".")  # labels, excluded, review 폴더가 있는 곳
LABEL_DIR = WORK_DIR / "labels"
EXCLUDE_DIR = WORK_DIR / "excluded"
OUT_DIR = WORK_DIR / "review"
TILE = 160  # px. 덩어리 한 칸의 크기
COLS = 10  # 한 줄에 놓는 칸 수


def tile(path: Path) -> np.ndarray:
    """덩어리 하나를 TILE 크기 칸에 맞추고 아래에 파일 이름을 쓴다."""
    with np.load(path) as data:
        color, mask, edge = data["color"].copy(), data["mask"], bool(data["edge"])
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cv2.drawContours(color, contours, -1, (0, 255, 0), 2)
    scale = (TILE - 8) / max(color.shape[:2])
    img = cv2.resize(color, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    cell = np.full((TILE + 24, TILE, 3), 255, np.uint8)
    cell[4 : 4 + img.shape[0], 4 : 4 + img.shape[1]] = img
    cv2.putText(cell, path.stem, (4, TILE + 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255) if edge else (0, 0, 0), 1)
    return cell


def sheet(paths: list[Path]) -> np.ndarray:
    cells = [tile(p) for p in paths]
    cells += [np.full_like(cells[0], 255)] * (-len(cells) % COLS)  # 마지막 줄 빈칸 채우기
    return np.vstack([np.hstack(cells[r : r + COLS]) for r in range(0, len(cells), COLS)])


def main() -> None:
    if not LABEL_DIR.is_dir():
        raise SystemExit(f"{LABEL_DIR.as_posix()} 폴더가 없습니다. 3_label_blobs.py{' sample을' if PRACTICE else '를'} 먼저 실행하세요.")
    OUT_DIR.mkdir(exist_ok=True)
    folders = sorted(d for d in LABEL_DIR.iterdir() if d.is_dir())
    if EXCLUDE_DIR.is_dir():
        folders.append(EXCLUDE_DIR)
    for d in folders:
        paths = sorted(d.glob("*.npz"))
        if not paths:
            print(f"{d.name}: 0개")
            continue
        out = OUT_DIR / f"{d.name}.png"
        cv2.imencode(".png", sheet(paths))[1].tofile(out)  # cv2.imwrite는 한글 파일 이름을 저장하지 못한다
        print(f"{d.name}: {len(paths)}개, {out}")


if __name__ == "__main__":
    main()
