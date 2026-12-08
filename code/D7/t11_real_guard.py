"""D7 t11 — real 실행은 base_target.json, place.json, robot.json이 모두 실습실 값(practice가 false)일 때만 움직인다. 하나라도 연습 파일이면 거부한다.

실행: python t11_real_guard.py
"""


# 파일 이름: practice 값 (False = 실습실 값, True = 연습 파일, 키가 없으면 None)
cases = {
    "place.json이 연습 파일": {"base_target.json": False, "place.json": True, "robot.json": False},
    "세 파일 모두 실습실 값": {"base_target.json": False, "place.json": False, "robot.json": False},
    "robot.json에 키 없음": {"base_target.json": False, "place.json": False, "robot.json": None},
}
# 연습 파일이 하나라도 있으면 real은 로봇에 연결하지 않는다
for title, files in cases.items():
    # TODO(빈칸): practice가 False가 아닌 파일의 이름만 모은 리스트를 만든다.
    blocked = ____
    print(f"{title}: 연습 파일 {blocked} →", "real 거부" if blocked else "real 허용")
