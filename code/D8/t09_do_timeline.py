"""D8 t09 — 경유점 도착 시각을 거리 ÷ 속도와 기다린 시간으로 이어 붙인다.

실행: python t09_do_timeline.py
"""

GRIP_WAIT_S = 0.5
legs = [(137.7, 20), (137.7, 20), (373.3, 80), (140.0, 20), (140.0, 20)]  # 1→2, 2→3 … 5→6 (거리 mm, 속도 mm/s)

arrive = [0.0]  # 1번 도착을 0 s로 둔다
for n, (mm, v) in enumerate(legs, 2):
    wait = GRIP_WAIT_S if n in (3, 6) else 0.0  # 2번, 5번에서 DO를 바꾼 뒤 기다린다
    # TODO(빈칸): n번 도착 시각 = 앞 경유점 도착 시각 + 기다린 시간 + 거리 ÷ 속도
    arrive.append(____)
print("도착 시각 (s):")
print([round(a, 2) for a in arrive])
print(f"DO 켬 {arrive[1]:.2f} s, 끔 {arrive[4]:.2f} s")
print(f"켜진 시간 {arrive[4] - arrive[1]:.2f} s")
