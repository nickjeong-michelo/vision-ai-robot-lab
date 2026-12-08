"""D7 t13 — 물체 자리를 바꾼 뒤 D5, D6을 다시 실행하지 않으면 2_move_path.py는 옛 base_target.json 자리로 간다. 앞 회와 자리가 같으면 다시 실행하지 않았다는 신호다.

실행: python t13_moved.py
"""

import itertools
import math

MOVED_MM = 10.0
runs = [(535.5, 98.0), (382.1, 195.4), (382.1, 195.4), (602.5, -127.8), (579.5, 99.9)]  # 회별 base_target.json X, Y (mm). 연습용 예시 값

for n, (before, now) in enumerate(itertools.pairwise(runs), 2):
    # TODO(빈칸): 앞 회(before)와 이번 회(now) 물체 자리 사이 거리(mm)를 구한다.
    gap = ____
    print(f"{n}회: 앞 회에서 {gap:.1f} mm →", "자리가 바뀌었다" if gap >= MOVED_MM else "자리 그대로, D5, D6을 다시 했나?")
