"""D7 t05 — 구간 예상 시간 = 앞 경유점에서 온 거리 ÷ 속도. 2_move_path.py segment_seconds()의 핵심 줄이다.

실행: python t05_segment_seconds.py
"""

import itertools
import math

path = [  # (이름, (X, Y, Z) mm, 속도 mm/s)
    ("물체 위", (535.5, 98.0, 200.0), 80.0),
    ("집는 높이", (535.5, 98.0, 62.3), 20.0),
    ("다시 물체 위", (535.5, 98.0, 200.0), 20.0),
    ("놓을 곳 위", (400.0, -250.0, 200.0), 80.0),
]

for (_, before, _), (name, pos, speed) in itertools.pairwise(path):
    # TODO(빈칸): 앞 경유점(before)에서 이 경유점(pos)까지 거리(mm)를 속도로 나눈 시간(s)을 구한다.
    seconds = ____
    print(f"{name}: 예상 {seconds:.1f} s")
