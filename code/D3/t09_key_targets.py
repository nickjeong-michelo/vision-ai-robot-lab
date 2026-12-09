"""D3 t09 — 키를 누르면 덩어리를 옮길 폴더를 찾는다. 3_label_blobs.py의 targets 표다.

실행: python t09_key_targets.py
"""

from pathlib import Path

LABEL_DIR = Path("labels")
EXCLUDE_DIR = Path("excluded")
CLASSES = {1: "상자", 2: "원통", 3: "판"}

targets = {str(k): LABEL_DIR / f"{k}_{name}" for k, name in CLASSES.items()}
targets["x"] = EXCLUDE_DIR

for key in ("2", "x", "5", "X"):
    # TODO(빈칸): 키를 소문자로 바꿔(문자열 메서드 .lower(), 대문자 X도 x로 본다) targets에서 찾는다. 없는 키는 "아무 일 없음". 사전 .get(찾는 값, 없을 때 값)을 쓴다.
    target = ____
    print(repr(key), "→", target)
