"""D8 t14 — run_log.csv에서 실습실 실행 줄만 고른다.

실행: python t14_count_real.py
"""

from collections import Counter  # Counter: 같은 값이 몇 번 나왔는지 세어 주는 도구

LOG = [  # run_log.csv의 줄: 시각, 모드, 장면, 결과, 멈춘 이유
    ["11:05", "연습", "0", "완주", ""],
    ["13:31", "실습실", "-", "완주", ""],
    ["13:40", "실습실", "-", "2단계 검출", "물체 없음"],
    ["13:48", "실습실", "-", "완주", ""],
    ["14:50", "실습실", "-", "3단계 좌표변환", "변환 파일 없음"],
]

# TODO(빈칸): 모드 열(번호 1)이 "실습실"인 줄만 리스트로 모은다. 줄 목록의 변수 이름은 LOG다. [r for r in LOG if 조건] 꼴로 쓴다.
real_rows = ____
print("실습실 줄:", len(real_rows))
for result, n in Counter(r[3] for r in real_rows).items():
    print(f"  {result}: {n}")
