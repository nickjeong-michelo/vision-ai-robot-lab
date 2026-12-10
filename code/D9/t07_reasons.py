"""D9 t07 — 완주가 아닌 회의 (멈춘 단계, 멈춘 이유)를 센다.

실행: python t07_reasons.py
"""

from collections import Counter  # Counter: 같은 값이 몇 번 나왔는지 세어 주는 도구

rows = [
    {"결과": "완주", "멈춘 이유": ""},
    {"결과": "2단계 검출", "멈춘 이유": "TARGET이 클래스에 없습니다"},
    {"결과": "4단계 모션+DO", "멈춘 이유": "작업 범위 밖입니다"},
    {"결과": "2단계 검출", "멈춘 이유": "TARGET이 클래스에 없습니다"},
]

# TODO(빈칸): 결과가 「완주」가 아닌 줄만 센다. 「완주와 같지 않다」는 연산자 하나를 쓴다.
reasons = Counter((r["결과"], r["멈춘 이유"]) for r in rows if r["결과"] ____ "완주")
for (stage, reason), n in reasons.most_common():
    print(f"  {n}회  {stage}: {reason}")
