"""D3 t10 — 키를 누르면 덩어리를 옮길 폴더를 찾는다. 3_label_blobs.py의 targets 표다.

실행: python t10_key_targets.py
"""

from pathlib import Path

LABEL_DIR = Path("labels")
EXCLUDE_DIR = Path("excluded")
CLASSES = {1: "상자", 2: "원통", 3: "판"}

targets = {str(k): LABEL_DIR / f"{k}_{name}" for k, name in CLASSES.items()}
# TODO(빈칸): 키 "x"를 제외 폴더(EXCLUDE_DIR)로 연결한다.
____

for key in ("2", "x", "5", "X"):
    key = key.lower()  # 대문자 X도 x로 본다
    print(repr(key), "→", targets.get(key, "아무 일 없음"))
