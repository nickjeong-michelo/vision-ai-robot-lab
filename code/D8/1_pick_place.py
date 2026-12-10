"""D8 실습 1~4 — D7 경유점 6개를 지나며 2번에서 DO를 켜고 5번에서 끈다. 그리퍼가 없어 물체는 옮기지 않는다.

  홈 포즈 → 1 물체 위 → 2 집는 높이 [DO 켬] → 3 다시 물체 위 → 4 놓을 곳 위 → 5 놓는 높이 [DO 끔] → 6 다시 놓을 곳 위 → 홈 포즈
실행: python 1_pick_place.py         연습 로봇과 연습 그리퍼 (화면 출력만. 아무것도 움직이지 않는다)
      python 1_pick_place.py real    실습실 로봇 HCR-3A와 DO (강사와 함께, 비상정지 버튼 옆에 한 사람)
- 경로, 검사, 조 설정 4개(SAFE_Z_MM, DOWN_MM, TRAVEL_MM_S, NEAR_MM_S)는 D7 2_move_path.py를 그대로 쓴다
- 사진을 홈 포즈에서 찍었으므로 홈 포즈에서 출발하고 6번 뒤 홈 포즈로 돌아온다(D7과 같다). 로봇이 홈이 아니면 홈으로 돌려놓고 멈춘다
- 움직이기 전에 DO를 끈다. 지난 실행이 DO를 켠 채 멈췄을 수 있다
- 이동 중 멈추면 DO를 바꾸지 않는다. 그리퍼가 있으면 공중에서 물체를 떨어뜨리기 때문이다
- 실행마다 captures/pick_place_log.csv에 한 줄을 더한다: 물체·놓을 곳 자리, 예상 시간, DO를 켜고 끈 경유점 번호, 완주 여부 (submit.py가 읽는다)
필요: ../D7/2_move_path.py(빈칸 채운 것), ../D7/place.json, ../D6/robot_io.py, ../D6/robot.json, ../D6/base_target.json
"""

import csv
import importlib
import math
import sys
import time
from datetime import datetime
from pathlib import Path

import gripper_io

D7_DIR = Path("../D7")
if not (D7_DIR / "2_move_path.py").exists():
    raise SystemExit("../D7/2_move_path.py가 없습니다. 먼저 code/D8 폴더로 옮겨(cd code/D8) 실행하세요. 이미 code/D8이면 code/D8을 code/D7 옆에 두세요.")
if any("_" * 4 in line.split("#")[0] for line in (D7_DIR / "2_move_path.py").read_text(encoding="utf-8").splitlines()):
    raise SystemExit("../D7/2_move_path.py에 빈칸(밑줄 4개)이 남아 있습니다. D7 빈칸을 먼저 채우세요.")
sys.path.insert(0, str(D7_DIR))  # D7 2_move_path.py를 고치지 않고 그대로 쓴다
move_path = importlib.import_module("2_move_path")  # 파일 이름이 숫자로 시작해 import 문으로는 못 가져온다
robot_io = move_path.robot_io

PLACE_PATH = D7_DIR / "place.json"
# TODO(빈칸 1): DO를 켤 경유점 번호. 파일 맨 위 설명의 경유점 줄에서 집는 높이가 몇 번인지 찾는다.
GRIP_AT = ____  # 이 경유점에 도착하면 DO를 켠다 (집는 높이)
RELEASE_AT = 5  # 이 경유점에 도착하면 DO를 끈다 (놓는 높이)
PICK_LOG = Path("captures/pick_place_log.csv")


def write_pick_log(row: dict) -> None:
    """실행마다 한 줄을 더한다. 제출 확인(submit.py)이 이 파일을 읽는다."""
    PICK_LOG.parent.mkdir(exist_ok=True)
    new = not PICK_LOG.exists()
    with PICK_LOG.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(row))
        if new:
            w.writeheader()
        w.writerow(row)


def main() -> None:
    if sys.argv[1:] not in ([], ["real"]):
        raise SystemExit("모드는 real만 쓴다. 연습은 인자 없이 실행하세요: python 1_pick_place.py")
    real = sys.argv[1:] == ["real"]
    target = move_path.read_json(move_path.BASE_PATH, "D6 2_to_base.py를 먼저 실행하세요.")
    place = move_path.read_json(PLACE_PATH, "D7 폴더에서 0_make_sample.py(연습)나 1_save_place.py(실습실)를 먼저 실행하세요.")
    if not move_path.ROBOT_PATH.exists():
        raise SystemExit("../D6/robot.json이 없습니다. D6 폴더에서 0_make_sample.py를 실행하거나 강사의 파일을 받으세요.")
    limits = robot_io.load_limits(move_path.ROBOT_PATH)
    if real:
        for path, data in ((move_path.BASE_PATH, target), (PLACE_PATH, place)):
            if data.get("practice") is not False:
                raise SystemExit(f"{path.as_posix()}이 연습 파일입니다. 실습실 장비로 다시 만드세요.")
    if math.dist((target["x_mm"], target["y_mm"]), (place["x_mm"], place["y_mm"])) < move_path.SAME_SPOT_MM:
        raise SystemExit("물체와 놓을 곳이 같은 자리입니다. 물체를 집을 자리에 두고 다시 실행하세요. 연습 장면에서 멈췄으면 다른 장면 번호로 실행합니다(예: python 2_run_all.py 1).")
    for label, spot in (("물체", target), ("놓을 곳", place)):
        if spot["z_mm"] + move_path.DOWN_MM >= move_path.SAFE_Z_MM:
            raise SystemExit(f"{label} 윗면 Z {spot['z_mm']:.1f} mm + DOWN_MM이 SAFE_Z_MM {move_path.SAFE_Z_MM:.0f} mm 이상입니다.")

    path = move_path.make_path(target, place, limits.tool_rotation_deg)
    print(f"경로: {target['name']} → 놓을 곳  (DO: {GRIP_AT}번 {path[GRIP_AT - 1][0]}에서 켬, {RELEASE_AT}번 {path[RELEASE_AT - 1][0]}에서 끔)")
    move_path.print_path(path)
    try:
        move_path.check_path(path, limits)
    except robot_io.SafetyError as e:
        raise SystemExit(f"안전 검사: {e} 아무 경유점으로도 움직이지 않았습니다.") from None
    print("경로 검사 통과: 경유점 6개 모두 최저 허용 높이, 작업 범위, 속도, 제한 시간 안")

    seconds = [s for s in move_path.segment_seconds(path) if s is not None]  # 2~6번 예상 시간
    robot = None
    gripper = None
    do_on = False
    on_n = off_n = 0  # DO를 켠 / 끈 경유점 번호. 아직 안 바꿨으면 0
    done = False
    started = False  # 첫 이동을 시작했는가. 시작 전에 멈춘 실행(빈칸 등)은 로그에 남기지 않는다
    where = "로봇 연결"  # 멈춘 곳을 알려 주는 말
    try:
        robot = robot_io.connect(real, limits)  # 실습실이면 펜던트 브리지 스크립트가 접속할 때까지 기다린다
        where = "그리퍼 연결"
        gripper = gripper_io.connect_gripper(real, limits, robot)
        # TODO(빈칸 2): RELEASE_AT에 도착하면 DO를 끄는 gripper 메서드 이름. gripper.grip과 짝이고, 이름은 gripper_io.py에 있다.
        do_steps = {GRIP_AT: (gripper.grip, True), RELEASE_AT: (gripper.____, False)}  # 도착하면 부를 메서드, 부른 뒤 DO 상태
        where = "홈 포즈 확인"
        if real:
            input("위 경로를 확인했고, 비상정지 버튼 옆에 한 사람이 서 있고 로봇 주변이 비었으면 Enter > ")
        robot_io.require_home(robot, limits)  # 사진을 찍은 홈 포즈에서 출발한다. 아니면 홈으로 돌려놓고 멈춘다
        gripper.release()  # 시작 전에 끈다
        started = True
        for n, (name, pose, speed) in enumerate(path, 1):
            where = f"경유점 {n}({name})로 가는 중"
            start = time.monotonic()
            robot_io.move_to(robot, limits, pose, speed)
            if real:
                print(f"  {n} {name} 도착 {time.monotonic() - start:.1f} s")
            if n in do_steps:
                switch, after = do_steps[n]
                switch()
                do_on = after
                on_n, off_n = (n, off_n) if after else (on_n, n)
                time.sleep(gripper_io.GRIP_WAIT_S)
        where = "홈 포즈로 돌아오는 중"
        robot_io.move_home(robot, limits)  # 6번 뒤 관절 이동으로 홈 포즈에 돌아온다
        done = True
    except robot_io.SafetyError as e:
        if not started:  # 첫 이동 전에 멈췄다. DO도 바꾸지 않았다
            again = "위 안내대로 한 뒤 D5 촬영부터 다시 실행합니다" if where == "홈 포즈 확인" else "원인을 해결한 뒤 다시 실행합니다"
            raise SystemExit(f"안전 검사: {e}\n{where}에서 멈췄습니다. 첫 이동 전이라 DO는 바뀌지 않았습니다. {again}.") from None
        state = "DO가 켜진 채" if do_on else "DO가 꺼진 채"
        raise SystemExit(
            f"안전 검사: {e}\n강사가 펜던트로 끝단을 SAFE_Z_MM 높이로 올리고, DO가 켜져 있으면 I/O 화면에서 끈 뒤 처음부터 다시 실행합니다.\n"
            f"{where}에 {state} 멈췄습니다. 다음 동작으로 가지 않고 DO도 바꾸지 않습니다."
        ) from None
    finally:
        if gripper is not None:
            gripper.disconnect()
        if robot is not None:
            robot.close()
        if started:
            write_pick_log(
                {
                    "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "mode": "real" if real else "practice",
                    "object_x_mm": target["x_mm"],
                    "object_y_mm": target["y_mm"],
                    "grip_z_mm": path[1][1].z_mm,
                    "place_x_mm": place["x_mm"],
                    "place_y_mm": place["y_mm"],
                    "expected_total_s": round(sum(seconds), 1),
                    "expected_do_on_s": round(sum(seconds[1:4]) + gripper_io.GRIP_WAIT_S, 1),
                    "do_on_waypoint": on_n,
                    "do_off_waypoint": off_n,
                    "completed": str(done).lower(),
                }
            )
    print(f"완주: 경유점 6개를 모두 지났고, DO를 {GRIP_AT}번에서 켜고 {RELEASE_AT}번에서 껐습니다.")


if __name__ == "__main__":
    main()
