"""D6 t09 — 연습 파일로 계산한 목표로는 실습실 로봇 실행을 거부한다. 3_move_above.py의 practice 검사 줄과 같다.

실행: python t09_practice_gate.py
"""

cases = {
    "실습실 파일로 계산": {"practice": False},
    "연습 파일로 계산": {"practice": True},
    "practice 항목이 없음": {},
    "practice가 글자 'false'": {"practice": "false"},
}
refused = 0
for name, base in cases.items():
    # TODO(빈칸): practice가 False가 아니면 True. base.get("practice")를 False와 `is not`으로 비교한다.
    refuse = ____
    refused += refuse
    print(f"{name}: {'거부' if refuse else '통과'}")
print(f"거부 {refused}건 / {len(cases)}건")
