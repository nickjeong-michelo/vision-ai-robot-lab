"""D7 t09 — 구간에 걸린 실제 시간은 도착한 때 시각에서 출발한 때 시각을 뺀다. 2_move_path.py가 「n 이름 도착 … s」를 출력하는 줄이다. 로봇 이동 대신 잠깐 쉬는 것으로 흉내 낸다.

실행: python t09_elapsed.py
"""

import time

segments = [("집는 높이", 6.9, 0.3), ("다시 물체 위", 6.9, 0.6)]  # (이름, 예상 s, 흉내 낼 실제 s)
total = 0.0
for n, (name, expected, work) in enumerate(segments, 2):
    start = time.monotonic()
    time.sleep(work)  # 실제로는 robot_io.move_to가 이동하고 도착을 기다린다
    # TODO(빈칸): 지금 시각(time.monotonic())에서 start를 뺀 시간(s)을 구한다.
    elapsed = ____
    print(f"  {n} {name} 도착 {elapsed:.1f} s  (예상 {expected} s)")
    total += elapsed
print(f"실제 합계: {total:.1f} s")
