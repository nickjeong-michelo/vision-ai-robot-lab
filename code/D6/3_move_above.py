"""D6 실습 3, 4 — base_target.json의 물체 중심 위 띄우는 높이로 끝단을 보낸다. 내려가서 집지 않는다.

실행: python 3_move_above.py         연습 로봇 (화면 출력만. 아무것도 움직이지 않는다)
      python 3_move_above.py real    실습실 로봇 HCR-3A (강사와 함께, 비상정지 버튼 옆에 한 사람)
- 이동은 robot_io.move_to 한 곳을 거친다. 안전 검사 5가지 중 하나라도 걸리면 움직이지 않는다
- 연습 파일(0_make_sample.py가 만든 것)로 계산한 base_target.json으로는 실습실 로봇을 움직이지 않는다
필요: base_target.json (2_to_base.py), robot.json(1_save_home.py가 홈 포즈를 저장한 것)
흐름: 홈 포즈에서 시작(아니면 홈으로 돌려놓고 멈춘다) → 물체 위로 이동 → 자로 잰 뒤 Enter → 곧게 올린 뒤 홈 포즈로 관절 이동
      사진을 홈 포즈에서 찍었으므로 시작도 홈이어야 하고, 끝나면 다시 홈에 서 있어야 다음 촬영이 맞는다
결과: 도착하면 captures/move_log.csv에 목표를 한 줄 덧붙인다. 제출 파일이다
"""

import json
import sys
from pathlib import Path

import robot_io

BASE_PATH = Path("base_target.json")
CLEARANCE_MM = 100.0  # 띄우는 높이: 물체 윗면에서 끝단까지 높이(mm). 끝단 길이와 TCP 설정(로봇에 끝단 위치를 알려 주는 설정)은 강사가 확인한다
SPEED_MM_S = 20.0  # robot.json의 speed_max_mm_s 이하
LOG_PATH = Path("captures") / "move_log.csv"


def append_log(real: bool, name: str, pose: robot_io.Pose) -> None:
    """도착한 이동의 목표 좌표를 move_log.csv 끝에 한 줄 덧붙인다."""
    LOG_PATH.parent.mkdir(exist_ok=True)
    new_file = not LOG_PATH.exists()
    with LOG_PATH.open("a", encoding="utf-8", newline="") as f:
        if new_file:
            f.write("mode,name,x_mm,y_mm,z_mm,clearance_mm\n")
        f.write(f"{'real' if real else 'practice'},{name},{pose.x_mm:.1f},{pose.y_mm:.1f},{pose.z_mm:.1f},{CLEARANCE_MM:.1f}\n")


def main() -> None:
    args = sys.argv[1:]
    if args not in ([], ["real"]):
        raise SystemExit(f"모드는 소문자 real만 쓴다. '{' '.join(args)}'는 쓸 수 없다. 연습은 인자 없이 python 3_move_above.py, 실습실은 python 3_move_above.py real")
    real = args == ["real"]
    if not BASE_PATH.exists():
        raise SystemExit("base_target.json이 없습니다. 2_to_base.py를 먼저 실행하세요.")
    try:
        base = json.loads(BASE_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        raise SystemExit("base_target.json이 깨져 있습니다. 2_to_base.py를 다시 실행해 새로 만드세요.") from None
    limits = robot_io.load_limits()
    if real and base.get("practice") is not False:
        raise SystemExit("base_target.json을 연습 파일로 계산했습니다. 실습실 intrinsics.json, T_base_cam.json으로 다시 계산하세요.")

    pose = robot_io.Pose(base["x_mm"], base["y_mm"], base["z_mm"] + CLEARANCE_MM, limits.tool_rotation_deg)
    print(f"목표: {base['name']} 중심 위 {CLEARANCE_MM:.0f} mm  X {pose.x_mm:.1f}  Y {pose.y_mm:.1f}  Z {pose.z_mm:.1f} mm")
    robot = robot_io.connect(real, limits)
    try:
        if real:
            input("비상정지 버튼 옆에 한 사람이 서 있고 로봇 주변이 비었으면 Enter > ")
        robot_io.require_home(robot, limits)  # 사진을 홈 포즈에서 찍었으니 시작도 홈이어야 한다
        robot_io.move_to(robot, limits, pose, SPEED_MM_S)
        append_log(real, base["name"], pose)
        print("도착. 끝단 바로 아래와 물체 중심 표시 사이를 자로 잰다(실습 4).")
        if real:
            input("자로 잰 뒤 Enter를 누르면 홈 포즈로 돌아갑니다(관절 이동) > ")
        else:
            print("연습: 자로 재는 단계입니다. Enter를 누른 것으로 보고 홈 포즈로 돌아갑니다.")
        robot_io.move_home(robot, limits)  # 직선 이동은 특이점에 걸릴 수 있어 관절 이동으로 돌아온다
        print("홈 포즈로 돌아왔습니다.")
    except robot_io.SafetyError as e:
        raise SystemExit(f"안전 검사: {e}") from None
    finally:
        robot.close()


if __name__ == "__main__":
    main()
