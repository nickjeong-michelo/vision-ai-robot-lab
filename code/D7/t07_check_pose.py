"""D7 t07 — D6 robot_io에는 경유점 하나를 검사하는 함수가 있다. 최저 허용 높이, 작업 범위, 속도 중 하나라도 어긋나면 SafetyError가 난다. 2_move_path.py 빈칸 2와 같은 호출이다. 로봇은 움직이지 않는다.

실행: python t07_check_pose.py   (code/D6 옆 code/D7 폴더에서)
"""


import sys
from pathlib import Path

if not Path("../D6/robot_io.py").exists():
    raise SystemExit("../D6/robot_io.py가 없습니다. code/D7 폴더에서 실행하세요: cd code/D7")
sys.path.insert(0, "../D6")  # code/D6 폴더의 robot_io.py를 읽는다
import robot_io

# 연습 robot.json 값을 직접 적었다. 실습실 robot.json은 읽지 않는다
# 순서: 연습 여부, IP, Z 하한 30, 작업 범위 X 250~750 · Y -350~350 · Z 30~400, 속도 상한 100, 제한 시간 60 s, 끝단 자세
limits = robot_io.Limits(True, None, 30.0, ((250, 750), (-350, 350), (30, 400)), 100.0, 60.0, (180.0, 0.0, 0.0))
# (이름, Y, Z, 속도): 위 연습 값으로 짠 사례
cases = [("정상", 260, 200, 80), ("낮음", 98, 22.3, 20), ("범위 밖", -400, 200, 80), ("빠름", 260, 200, 150)]
for name, y, z, speed in cases:
    pose = robot_io.Pose(680.0, y, z, limits.tool_rotation_deg)
    try:
        # TODO(빈칸): D6 robot_io에서 검사 2~4(최저 허용 높이, 작업 범위, 속도)를 하는 함수 이름을 ____ 자리에 쓴다. D6 robot_io.py에서 이름이 check_로 시작하는 def 줄을 찾는다.
        robot_io.____(limits, pose, speed)
        print(f"{name}: 통과")
    except robot_io.SafetyError as e:
        print(f"{name}: 검사 실패 ({e})")
