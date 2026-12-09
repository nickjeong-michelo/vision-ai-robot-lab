"""D8 t10 — practice가 false인 파일만 실습실 모드에 쓴다. 키가 없으면 연습으로 본다.

실행: python t10_practice_gate.py
"""

files = {
    "연습 place.json": {"practice": True},
    "실습실 place.json": {"practice": False},
    "practice 키가 없는 파일": {},
}

for name, data in files.items():
    # TODO(빈칸): practice가 False가 아니면 True. 키가 없거나 True인 경우도 True가 나와야 한다. data["practice"]는 키가 없으면 KeyError가 나므로, 키가 없으면 None을 돌려주는 딕셔너리의 .get 메서드를 쓴다.
    blocked = ____
    print(f"{name}: real로 {'못 쓴다' if blocked else '쓴다'}")
