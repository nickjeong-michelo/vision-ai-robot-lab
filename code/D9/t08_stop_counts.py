"""D9 t08 — 멈춘 단계별 횟수를 단계 이름으로 센다.

실행: python t08_stop_counts.py
"""

from collections import Counter  # Counter: 같은 값이 몇 번 나왔는지 세어 주는 도구

STAGES = ("촬영", "검출", "좌표변환", "모션+DO")
results = ["완주", "2단계 검출", "완주", "4단계 모션+DO", "2단계 검출"]
stops = Counter(results)

for i, s in enumerate(STAGES, 1):
    # TODO(빈칸): 멈춘 단계 이름이 든 변수. 결과 칸에는 「2단계 검출」처럼 적혀 있다.
    print(i, s, stops[f"{i}단계 {____}"])
print("한 번도 없는 결과를 Counter에서 찾으면:", stops["1단계 촬영"])
