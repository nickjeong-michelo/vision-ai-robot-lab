"""D7 t13 — 물체 자리를 바꾼 뒤 D5, D6을 다시 실행하지 않으면 2_move_path.py는 옛 base_target.json 자리로 간다. 앞 회와 자리가 같으면 다시 실행하지 않았다는 신호다.

실행: python t13_moved.py
"""

import itertools
import math

MOVED_MM = 10.0
runs = [(535.5, 98.0), (382.1, 195.4), (382.1, 195.4), (602.5, -127.8), (579.5, 99.9)]  # 회별 base_target.json X, Y (mm). 연습용 예시 값

gaps = [math.dist(before, now) for before, now in itertools.pairwise(runs)]  # 앞 회와의 거리 (mm). 2회부터
for n, gap in enumerate(gaps, 2):
    print(f"{n}회: 앞 회에서 {gap:.1f} mm")
# TODO(빈칸): 앞 회와의 거리가 MOVED_MM보다 가까운 회의 번호만 모은 리스트를 만든다. gaps의 첫 값이 2회다.
same = ____
print("자리 그대로인 회:", same)
