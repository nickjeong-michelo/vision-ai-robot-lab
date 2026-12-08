"""D8 t15 — 단계별 시간에서 가장 오래 걸린 단계를 찾는다.

실행: python t15_slowest_stage.py
"""

STAGES = ("촬영", "검출", "좌표변환", "모션+DO")
seconds = [3.1, 7.4, 0.2, 41.8]  # 연습용 예시 값 (s)

# TODO(빈칸): seconds에서 가장 큰 값이 몇 번째(0부터)인지 쓴다.
slowest = ____
print(f"가장 오래 걸린 단계: {STAGES[slowest]} {seconds[slowest]} s")
for name, s in zip(STAGES, seconds):
    print(f"  {name:6} {s:5.1f} s  {s / sum(seconds):4.0%}")
print(f"합계 {sum(seconds):.1f} s")
print("→ 기다림이 가장 긴 단계")
