"""D3 t01 — 클래스 번호와 이름으로 labels 폴더 이름을 만든다. 3_label_blobs.py가 덩어리를 옮길 폴더다.

실행: python t01_class_folder.py
"""

from pathlib import Path

LABEL_DIR = Path("labels")
CLASSES = {1: "상자", 2: "원통", 3: "판"}

# TODO(빈칸): 폴더 이름에서 번호와 이름 사이에 들어가는 글자 하나를 따옴표 안에 적는다. 예: labels/1_상자
SEP = ____

for k, name in CLASSES.items():
    folder = LABEL_DIR / f"{k}{SEP}{name}"
    print(k, "→", folder)
