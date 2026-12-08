"""D7 t01 — 연습 파일로 만든 값은 practice가 true로 남아 실습실 로봇에 쓰지 못한다. 1_save_place.py가 base_target.json의 practice 값을 place.json에 옮기는 방법이다.

실행: python t01_practice_flag.py
"""

# base_target.json 네 가지: 실습실 값, 연습 값, practice 키가 없는 파일, 글자로 쓴 값
files = {
    "실습실": {"practice": False},
    "연습": {"practice": True},
    "키 없음": {},
    "글자 false": {"practice": "false"},  # 불리언이 아니라 글자라 실습실 값으로 보지 않는다
}

for name, base in files.items():
    # TODO(빈칸): practice가 False일 때만 False, 나머지(True, 키 없음)는 True인 식을 쓴다.
    practice = ____
    print(f"{name}: practice = {practice}")
