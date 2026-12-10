"""D9 t11 — 기록 파일을 처음 만들 때만 열 이름 줄을 쓴다.

실행: python t11_append_header.py
"""

import csv
import tempfile
from pathlib import Path

log = Path(tempfile.mkdtemp()) / "demo_log.csv"


def write_demo(row: list[str]) -> None:
    # TODO(빈칸): 파일이 아직 없는지(Path의 exists()에 not을 붙인다). 열기 전에 물어야 한다. 열면 파일이 생긴다.
    new = ____
    with log.open("a", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["회", "결과"])
        w.writerow(row)


write_demo(["1", "완주"])
write_demo(["2", "2단계 검출"])
print(log.read_text(encoding="utf-8-sig"))
