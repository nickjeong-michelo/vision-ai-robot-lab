"""D9 t03 — 회마다 연습 장면 번호를 1씩 늘린다.

실행: python t03_scene_number.py
"""

FIRST_SCENE = 5  # 연습 장면 시작 번호. D8 실습 2에서 0~4번을 썼다
DEMO_RUNS = 5
used_in_d8 = range(5)  # 0~4번

for k in range(1, DEMO_RUNS + 1):
    # TODO(빈칸): k회째 장면 번호. 1회는 FIRST_SCENE이고, 회가 하나 늘 때마다 1씩 늘어난다.
    scene = ____
    print(f"{k}회  장면 {scene}번")
print("마지막 회 장면:", scene)
print("D8 실습 2의 0~4번과 겹치는 장면:", [s for s in range(FIRST_SCENE, scene + 1) if s in used_in_d8])
