"""D8 t15 — 실습실 줄에서 단계별 시간을 모두 더해 가장 오래 걸린 단계를 찾는다.

실행: python t15_slowest_stage.py
"""

STAGES = ("촬영", "검출", "좌표변환", "모션+DO")
rows = [  # 모드, 단계별 시간 4칸 (s). 연습용 예시 값
    ("연습", 0.4, 7.1, 0.2, 1.1),
    ("실습실", 3.1, 7.4, 0.2, 41.8),
    ("실습실", 3.4, 6.9, 0.3, 43.0),
]
real_rows = [r for r in rows if r[0] == "실습실"]  # t14와 같은 줄 고르기

# TODO(빈칸): 실습실 줄의 단계별 시간 합이 가장 큰 단계가 몇 번째(0부터)인지 쓴다. 시간 칸은 r[1]~r[4]다. max(range(4), key=함수)는 key 값이 가장 큰 i를 돌려준다. 아래 totals는 아직 없으니 key에서 real_rows를 직접 더한다(lambda i: …).
slowest = ____
totals = [sum(r[1 + i] for r in real_rows) for i in range(4)]
print(f"가장 느린 단계: {STAGES[slowest]}")
for name, t in zip(STAGES, totals):
    print(f"  {name} 평균 {t / len(real_rows):.1f} s {t / sum(totals):.0%}")
