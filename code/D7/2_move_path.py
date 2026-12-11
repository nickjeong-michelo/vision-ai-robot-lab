"""D7 실습 2~4 — 경유점 6개를 차례로 지나 물체 위에서 놓을 곳까지 간다. 그리퍼는 쓰지 않는다.

  홈 포즈 → 1 물체 위 → 2 집는 높이 → 3 다시 물체 위 → 4 놓을 곳 위 → 5 놓는 높이 → 6 다시 놓을 곳 위 → 홈 포즈
실행: python 2_move_path.py         연습 로봇 (화면 출력만. 아무것도 움직이지 않는다)
      python 2_move_path.py real    실습실 로봇 HCR-3A (강사와 함께, 비상정지 버튼 옆에 한 사람)
- 움직이기 전에 경유점 6개를 모두 검사한다. 하나라도 검사에 실패하면 1번으로도 움직이지 않는다
- 사진을 홈 포즈에서 찍었으므로 홈 포즈에서 출발한다. 로봇이 홈이 아니면 홈으로 돌려놓고 멈춘다(robot_io.require_home)
- 이동은 D6 robot_io.move_to 한 곳을 거친다. 한 구간에서 멈추면 다음 경유점으로 가지 않는다. 홈에서 1번까지는 직선 이동이다
- 6번 뒤에는 관절 이동으로 홈 포즈에 돌아온다(robot_io.move_home). 홈 복귀 시간은 path_log.csv에 넣지 않는다
- 경로 표 끝 열 「그리퍼가 있으면 TCP rz」는 평행 그리퍼가 물체의 짧은 변을 물도록 끝단을 돌릴 때의 rz다. 계산해서 출력만 한다.
  실제 이동은 홈 포즈 자세 그대로다(이번 과정에는 그리퍼가 없다). 식은 gripper_rz_deg() 설명을 본다
필요: ../D6/robot_io.py, ../D6/robot.json, ../D6/base_target.json, place.json (0_make_sample.py 또는 1_save_place.py)
결과: 검사를 통과해 이동을 시작한 실행마다 captures/path_log.csv에 한 줄 덧붙는다. 제출 파일이다
"""

import importlib
import itertools
import json
import math
import sys
import time
from pathlib import Path

D6_DIR = Path("../D6")
if not (D6_DIR / "robot_io.py").exists():
    raise SystemExit("../D6/robot_io.py가 없습니다. code/D7을 code/D6 옆에 두세요.")
sys.path.insert(0, str(D6_DIR))  # D6 robot_io.py를 고치지 않고 그대로 쓴다
robot_io = importlib.import_module("robot_io")

BASE_PATH = D6_DIR / "base_target.json"
ROBOT_PATH = D6_DIR / "robot.json"
PLACE_PATH = Path("place.json")
SAFE_Z_MM = 200.0  # 옮길 때 높이(끝단 Z, 베이스 기준). 작업대 위 가장 높은 물건 윗면 Z + DOWN_MM보다 높게.
DOWN_MM = 20.0  # 내려갔을 때 물체 윗면에서 끝단까지. 오늘은 그리퍼가 없어 물체에 닿지 않게 둔다
TRAVEL_MM_S = 20.0  # 옮길 때 높이에서 움직이는 속도. 조 설정 속도는 robot.json의 speed_max_mm_s 이하로 (실습실 상한 20 mm/s)
NEAR_MM_S = 20.0  # 물체 가까이에서 내려가고 올라오는 속도
SAME_SPOT_MM = 50.0  # 물체와 놓을 곳이 이보다 가까우면 같은 자리로 본다
LOG_PATH = Path("captures") / "path_log.csv"
JAW_OFFSET_FROM_TOOL_X_DEG = 0.0  # 가정: 그리퍼 턱이 벌어지는 방향이 홈 포즈에서 도구 X축과 같다(0°). 그리퍼를 달면 실제 장착 각도로 고친다
WRIST_RZ_RANGE_DEG = (-150.0, 150.0)  # 가정: 손목이 돌 수 있는 rz 범위. 실습실 값은 강사에게 확인한다. 밖이면 경고만 하고 멈추지 않는다


def read_json(path: Path, hint: str) -> dict:
    if not path.exists():
        raise SystemExit(f"{path.as_posix()}이 없습니다. {hint}")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except ValueError:
        raise SystemExit(f"{path.as_posix()}이 깨져 있습니다. {hint}") from None


def make_path(target: dict, place: dict, rotation: tuple[float, float, float]) -> list[tuple]:
    """경유점 6개를 (이름, 자세, 속도)로 돌려준다."""

    def at(spot: dict, z_mm: float):
        return robot_io.Pose(spot["x_mm"], spot["y_mm"], z_mm, rotation)

    return [
        ("물체 위", at(target, SAFE_Z_MM), TRAVEL_MM_S),
        ("집는 높이", at(target, target["z_mm"] + DOWN_MM), NEAR_MM_S),
        ("다시 물체 위", at(target, SAFE_Z_MM), NEAR_MM_S),
        # TODO(빈칸): 4번 "놓을 곳 위". 1번 줄처럼 (이름, at(어디, 몇 높이), 속도)로 쓴다.
        ____,
        ("놓는 높이", at(place, place["z_mm"] + DOWN_MM), NEAR_MM_S),
        ("다시 놓을 곳 위", at(place, SAFE_Z_MM), NEAR_MM_S),
    ]


def fold_jaw_turn(deg: float) -> float:
    """그리퍼는 180° 돌려도 같은 모양으로 문다. 가장 적게 도는 각도가 되도록 [−90, 90) 안으로 접는다."""
    return (deg + 90.0) % 180.0 - 90.0


def gripper_rz_deg(yaw_base_deg: float, home_rotation: tuple[float, float, float]) -> float:
    """그리퍼가 짧은 변을 물 때의 TCP rz(°).

    짧은 변을 무는 방향(턱이 벌어지는 방향) = 긴 변 각도 + 90°.
    홈 포즈 턱 방향 = 홈 rz + JAW_OFFSET_FROM_TOOL_X_DEG (끝단이 아래를 보고 ry가 0이면 도구 X축은 베이스 XY에서 rz 방향).
    돌려야 할 각도 delta = 접기(턱 목표 방향 − 홈 턱 방향). 목표 rz = 홈 rz + delta. rz는 베이스 Z축 둘레 회전이라 delta가 그대로 더해진다.
    """
    home_rz = home_rotation[2]
    jaw_now = home_rz + JAW_OFFSET_FROM_TOOL_X_DEG
    return home_rz + fold_jaw_turn(yaw_base_deg + 90.0 - jaw_now)


def segment_seconds(path: list[tuple]) -> list[float | None]:
    """앞 경유점에서 오는 데 걸릴 예상 시간 = 거리 ÷ 속도. 1번은 시작 자세에 따라 달라 None."""
    seconds: list[float | None] = [None]
    for (_, before, _), (_, pose, speed) in itertools.pairwise(path):
        distance = math.dist((before.x_mm, before.y_mm, before.z_mm), (pose.x_mm, pose.y_mm, pose.z_mm))
        seconds.append(distance / speed)
    return seconds


def check_path(path: list[tuple], limits) -> None:
    """움직이기 전에 경유점을 모두 검사한다. 하나라도 검사에 실패하면 SafetyError."""
    for n, ((name, pose, speed), seconds) in enumerate(zip(path, segment_seconds(path)), 1):
        try:
            robot_io.check_pose(limits, pose, speed)
        except robot_io.SafetyError as e:
            raise robot_io.SafetyError(f"경유점 {n} {name}: {e}") from None
        if seconds is not None and seconds > limits.timeout_s:
            raise robot_io.SafetyError(
                f"경유점 {n} {name}: 예상 {seconds:.1f} s가 제한 시간 {limits.timeout_s:.0f} s보다 깁니다."
            )


def print_path(path: list[tuple], grip_rz_text: str | None = None) -> None:
    """grip_rz_text가 있으면 줄마다 「그리퍼가 있으면 TCP rz」 열을 붙인다. 물체를 들고 가도 방향은 그대로라 1~6번이 같은 값이다."""
    seconds = segment_seconds(path)
    for n, ((name, pose, speed), s) in enumerate(zip(path, seconds), 1):
        time_text = "   —" if s is None else f"{s:4.1f} s"
        grip = "" if grip_rz_text is None else f"  그리퍼가 있으면 TCP rz {grip_rz_text}"
        print(f"{n}  X {pose.x_mm:6.1f}  Y {pose.y_mm:7.1f}  Z {pose.z_mm:6.1f} mm  {speed:3g} mm/s  예상 {time_text}  {name}{grip}")
    print(f"예상 합계 2~6번: {sum(s for s in seconds if s is not None):.1f} s (거리 ÷ 속도. 빨라지고 느려지는 시간은 뺐다)")


def append_log(real: bool, target: dict, path: list[tuple], times: list[float]) -> None:
    """이번 실행을 path_log.csv 끝에 한 줄 덧붙인다. 경유점마다 실제로 걸린 시간(s)도 남긴다."""
    LOG_PATH.parent.mkdir(exist_ok=True)
    expected = sum(s for s in segment_seconds(path) if s is not None)
    cells = [f"{t:.2f}" for t in times] + [""] * (len(path) - len(times))
    row = ["real" if real else "practice", f"{target['x_mm']:.1f}", f"{target['y_mm']:.1f}", str(len(times)), f"{expected:.1f}", f"{sum(times[1:]):.1f}", *cells]
    new_file = not LOG_PATH.exists()
    with LOG_PATH.open("a", encoding="utf-8", newline="") as f:
        if new_file:
            f.write("mode,object_x_mm,object_y_mm,reached,expected_total_s,actual_total_s,t1_s,t2_s,t3_s,t4_s,t5_s,t6_s\n")
        f.write(",".join(row) + "\n")


def main() -> None:
    if sys.argv[1:] not in ([], ["real"]):
        raise SystemExit(f"모드는 소문자 real만 쓴다. '{' '.join(sys.argv[1:])}'는 쓸 수 없다. 연습은 인자 없이 python 2_move_path.py, 실습실은 python 2_move_path.py real")
    real = sys.argv[1:] == ["real"]
    for no, line in enumerate(Path(__file__).read_text(encoding="utf-8").splitlines(), 1):
        if "_" * 4 in line and not line.lstrip().startswith("#"):
            raise SystemExit(f"2_move_path.py {no}번째 줄에 빈칸이 남아 있습니다. 빈칸(make_path)을 채우고 다시 실행하세요.")
    target = read_json(BASE_PATH, "D6 2_to_base.py를 먼저 실행하세요.")
    place = read_json(PLACE_PATH, "연습이면 0_make_sample.py, 실습실이면 1_save_place.py를 먼저 실행하세요.")
    if not ROBOT_PATH.exists():
        raise SystemExit("../D6/robot.json이 없습니다. D6 폴더에서 0_make_sample.py를 실행하거나 강사의 파일을 받으세요.")
    limits = robot_io.load_limits(ROBOT_PATH)
    if real:
        for path, data in ((BASE_PATH, target), (PLACE_PATH, place)):
            if data.get("practice") is not False:
                raise SystemExit(f"{path.as_posix()}이 연습 파일입니다. 실습실 장비로 다시 만드세요.")
    if math.dist((target["x_mm"], target["y_mm"]), (place["x_mm"], place["y_mm"])) < SAME_SPOT_MM:
        raise SystemExit("물체와 놓을 곳이 같은 자리입니다. 물체를 집을 자리에 두고 D5, D6을 다시 실행하세요. 연습이면 D5에서 python 0_make_sample.py 1처럼 다른 장면 번호로 다시 만든 뒤 D5 python 2_pick_target.py sample, D6 python 2_to_base.py sample을 다시 실행합니다.")
    for label, spot in (("물체", target), ("놓을 곳", place)):
        if spot["z_mm"] + DOWN_MM >= SAFE_Z_MM:
            raise SystemExit(f"{label} 윗면 Z {spot['z_mm']:.1f} mm + DOWN_MM이 SAFE_Z_MM {SAFE_Z_MM:.0f} mm 이상입니다.")

    path = make_path(target, place, limits.tool_rotation_deg)
    print(f"경로: {target['name']} → 놓을 곳  (옮길 때 높이 Z {SAFE_Z_MM:.0f} mm, 윗면 위 {DOWN_MM:.0f} mm까지 내려간다)")
    if "yaw_base_deg" not in target:
        raise SystemExit("base_target.json에 yaw_base_deg가 없습니다. D6 2_to_base.py를 다시 실행하세요.")
    yaw = target["yaw_base_deg"]
    home_rotation = limits.home_pose.rotation_deg if limits.home_pose else limits.tool_rotation_deg  # 홈 포즈 저장 전이면 robot.json의 tool_rotation_deg
    if yaw is None:
        grip_rz_text = "각도 없음(돌리지 않아도 됨)"
    else:
        grip_rz = gripper_rz_deg(yaw, home_rotation)
        grip_rz_text = f"{grip_rz:.1f}°"
        print(f"긴 변 베이스 각도 {yaw:.1f}° → 짧은 변을 무는 방향 {yaw + 90.0:.1f}° → 홈 rz {home_rotation[2]:.1f}°에서 {grip_rz - home_rotation[2]:+.1f}° 돌린 rz {grip_rz:.1f}° (이번 과정은 출력만, 실제 이동은 홈 자세 그대로)")
        if not WRIST_RZ_RANGE_DEG[0] <= grip_rz <= WRIST_RZ_RANGE_DEG[1]:
            print(f"경고: rz {grip_rz:.1f}°가 손목 범위 {WRIST_RZ_RANGE_DEG[0]:.0f}~{WRIST_RZ_RANGE_DEG[1]:.0f}° 밖입니다. 그리퍼를 달면 이 자세로는 못 갑니다.")
    print_path(path, grip_rz_text)
    try:
        check_path(path, limits)
    except robot_io.SafetyError as e:
        raise SystemExit(f"안전 검사: {e} 아무 경유점으로도 움직이지 않았습니다.") from None
    print("경로 검사 통과: 경유점 6개 모두 최저 허용 높이, 작업 범위, 속도, 제한 시간 안")

    robot = None
    where = "로봇 연결"  # 멈춘 곳을 알려 주는 말
    times: list[float] = []
    started = False  # 첫 이동을 시작했는가. 시작 전에 멈춘 실행(Enter를 받지 못함 등)은 로그에 남기지 않는다
    try:
        robot = robot_io.connect(real, limits)  # 실습실이면 펜던트 브리지 스크립트가 접속할 때까지 기다린다
        where = "홈 포즈 확인"
        if real:
            input("위 경로를 확인했고, 비상정지 버튼 옆에 한 사람이 서 있고 로봇 주변이 비었으면 Enter > ")
        robot_io.require_home(robot, limits)  # 사진을 찍은 홈 포즈에서 출발한다. 아니면 홈으로 돌려놓고 멈춘다
        started = True
        for n, (name, pose, speed) in enumerate(path, 1):
            where = f"경유점 {n}({name})로 가는 중"
            start = time.monotonic()
            robot_io.move_to(robot, limits, pose, speed)
            times.append(time.monotonic() - start)
            if real:
                print(f"  {n} {name} 도착 {times[-1]:.1f} s")
        where = "홈 포즈로 돌아오는 중"
        robot_io.move_home(robot, limits)  # 6번 뒤 관절 이동으로 홈 포즈에 돌아온다
    except robot_io.SafetyError as e:
        raise SystemExit(f"안전 검사: {e}\n{where}에 멈췄습니다. 다음 동작으로 가지 않습니다.") from None
    finally:
        if robot is not None:
            robot.close()
        if started:
            append_log(real, target, path, times)
    print("완주: 경유점 6개를 모두 지나 홈 포즈로 돌아왔습니다.")


if __name__ == "__main__":
    main()
