"""dataset/의 npz를 읽어 본다.

실행: python read_dataset.py          (뷰어 창. 첫 사진부터)
      python read_dataset.py s030     (그 사진부터)
      python read_dataset.py list     (창 없이 전체 목록만 출력)
창: 스페이스/n/→ 다음, b/← 이전, q/Esc 끝
"""

import json
import sys
from pathlib import Path

import cv2
import numpy as np

DATA = Path(__file__).parent / "dataset"
NAMES = {int(k): v for k, v in json.loads((DATA / "classes.json").read_text(encoding="utf-8")).items()}
COLORS = {1: (0, 0, 255), 2: (0, 200, 0), 3: (255, 128, 0)}  # BGR: box 빨강, doll 초록, cup 파랑


def load(name: str):
    d = np.load(DATA / f"{name}.npz")
    return d["color"], d["masks"], d["labels"]  # color(H,W,3) BGR, masks(N,H,W) 0/1, labels(N)


def draw(name: str, pos: str = "") -> np.ndarray:
    color, masks, labels = load(name)
    img = color.copy()
    for m, k in zip(masks, labels):
        c = COLORS.get(int(k), (255, 255, 255))
        img[m > 0] = (0.5 * img[m > 0] + 0.5 * np.array(c)).astype(np.uint8)
        cs, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        cv2.drawContours(img, cs, -1, c, 2)
        y, x = np.argwhere(m > 0).min(axis=0)
        cv2.putText(img, NAMES.get(int(k), str(k)), (int(x), max(int(y) - 8, 20)), cv2.FONT_HERSHEY_SIMPLEX, 0.9, c, 2)
    cv2.putText(img, f"{name}  {pos}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 2)
    return img


names = sorted(p.stem for p in DATA.glob("s*.npz"))
if sys.argv[1:] == ["list"]:
    for n in names:
        _, masks, labels = load(n)
        print(n, f"물체 {len(labels)}개", [NAMES.get(int(k), k) for k in labels], f"마스크 {masks.shape}")
    sys.exit()

i = names.index(sys.argv[1]) if len(sys.argv) > 1 else 0
while True:
    cv2.imshow("dataset", cv2.resize(draw(names[i], f"{i + 1}/{len(names)}"), None, fx=0.6, fy=0.6))
    key = cv2.waitKeyEx(0)
    if key in (ord("q"), 27):
        break
    if key in (ord(" "), ord("n"), 2555904):
        i = (i + 1) % len(names)
    elif key in (ord("b"), 2424832):
        i = (i - 1) % len(names)
cv2.destroyAllWindows()
