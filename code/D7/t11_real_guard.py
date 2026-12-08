"""D7 t11 — real 실행은 base_target.json, place.json, robot.json이 모두 실습실 값(practice가 false)일 때만 움직인다고 보고 연습한다. 하나라도 연습 파일이면 거부한다.
실제 코드는 base_target.json, place.json은 practice가 false가 아니면(키 없음 포함) 거부하고(2_move_path.py), robot.json은 practice가 true일 때만 거부한다(D6 robot_io.connect). 이 파일은 세 파일에 같은 규칙을 쓴다.

실행: python t11_real_guard.py
"""

FILES = ("base_target.json", "place.json", "robot.json")
# 파일 순서대로 practice 값: False = 실습실 값, True = 연습 파일, None = 키 없음, "false" = 글자(불리언이 아니라 실습실 값으로 보지 않는다)
cases = {
    "place가 연습": (False, True, False),
    "모두 실습실": (False, False, False),
    "robot에 키 없음": (False, False, None),
    "base가 글자 false": ("false", False, False),
}
# 연습 파일이 하나라도 있으면 real은 로봇에 연결하지 않는다
for title, values in cases.items():
    files = dict(zip(FILES, values))
    # TODO(빈칸): practice가 False가 아닌 파일의 이름만 모은 리스트를 만든다.
    blocked = ____
    print(f"{title}: 연습 파일 {blocked} →", "real 거부" if blocked else "real 허용")
