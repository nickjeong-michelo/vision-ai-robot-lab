"""D6 제출 확인 — 오늘 낼 파일이 있는지 보고, 자로 잰 값을 넣는다.

실행: python submit.py
실습 4가 끝나면 아래 변수 세 개를 채우고 실행한다. 카메라와 로봇은 쓰지 않고 파일만 읽는다.
"""

import csv
import json
import math
from pathlib import Path

# 실습 4: 5회 오차(mm). 끝단 바로 아래 위치 − 물체 중심 + 표시를 자로 잰다. 부호는 작업대의 베이스 +X, +Y 화살표 기준.
# 회 순서대로 5개씩 넣는다. 예: [4.5, 5.0, 3.8, 6.1, 4.9]
ERROR_DX_MM = [None, None, None, None, None]
ERROR_DY_MM = [None, None, None, None, None]
# 실습 4: 2단계 통과 기준. 5회 모두 거리가 몇 mm 이내여야 하는지, 강사가 칠판에 적은 값(mm)
PASS_LIMIT_MM = None

CAPTURES = Path("captures")
BASE_LOG = CAPTURES / "base_log.csv"
MOVE_LOG = CAPTURES / "move_log.csv"
MAX_ABS_MM = 3000.0  # 로봇 팔이 닿을 수 있는 거리보다 충분히 큰 값. 이보다 크면 잘못 옮겨 적은 것으로 본다
MAX_ERROR_MM = 200.0

failed = 0


def report(state: str, label: str) -> None:
    global failed
    if state != "통과":
        failed += 1
    print(f"  {state:<5} {label}")


def read_json(path: str) -> dict | None:
    p = Path(path)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def read_rows(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def is_number(value: object, low: float, high: float) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and low <= value <= high


def check_json_numbers(label: str, path: str, keys: list[str], low: float, high: float) -> None:
    data = read_json(path)
    if data is None:
        report("없음", label)
    elif all(is_number(data.get(k), low, high) for k in keys):
        report("통과", label)
    else:
        report("범위 밖", f"{label}: {', '.join(keys)}가 숫자가 아니거나 범위 밖")


def check_base_target() -> None:
    data = read_json("base_target.json")
    if data is None:
        report("없음", "base_target.json")
    elif data.get("practice") is not False:
        report("범위 밖", "base_target.json: 연습 파일로 계산한 값입니다. 실습실 intrinsics.json, T_base_cam.json으로 2_to_base.py를 다시 실행하세요")
    elif all(is_number(data.get(k), -MAX_ABS_MM, MAX_ABS_MM) for k in ("x_mm", "y_mm", "z_mm")):
        report("통과", "base_target.json의 x_mm, y_mm, z_mm (실습실 값)")
    else:
        report("범위 밖", "base_target.json의 x_mm, y_mm, z_mm가 숫자가 아니거나 너무 큽니다")


def check_practice_false(path: str) -> None:
    data = read_json(path)
    if data is None:
        report("없음", path)
    elif data.get("practice") is False:
        report("통과", f"{path}의 practice가 false")
    else:
        report("범위 밖", f"{path}: 연습 파일입니다(practice가 false가 아님)")


def show_check_moves(rows: list[dict]) -> None:
    """검산: base_log.csv에서 이어진 두 줄의 차이 (옮긴 뒤 − 옮기기 전)."""
    rows = [r for r in rows if r["practice"] == "False"]  # 연습 파일로 계산한 줄은 세지 않는다
    if len(rows) < 3:
        report("없음", f"base_log.csv에 실습실 값으로 계산한 세 줄 이상 (지금 {len(rows)}줄. 옮기기 전, +X 50 mm, +Y 50 mm. 연습 파일 줄은 세지 않는다)")
        return
    report("통과", "base_log.csv에 실습실 값으로 계산한 세 줄 이상 (옮기기 전, +X 50 mm, +Y 50 mm)")
    for name, a, b in (("+X로 옮김", rows[-3], rows[-2]), ("+Y로 옮김", rows[-2], rows[-1])):
        dx, dy = float(b["x_mm"]) - float(a["x_mm"]), float(b["y_mm"]) - float(a["y_mm"])
        print(f"        {name}: ΔX {dx:+.1f} mm  ΔY {dy:+.1f} mm")


def check_photo() -> None:
    found = [p for p in CAPTURES.glob("first_move.*") if p.suffix.lower() in (".jpg", ".jpeg", ".png")]
    report("통과" if found else "없음", "captures/first_move.jpg (끝단이 물체 위에 선 사진)")


def real_moves() -> list[dict]:
    return [r for r in read_rows(MOVE_LOG) if r["mode"] == "real"]


def margin_mm(row: dict, workspace: dict) -> float:
    """목표 X, Y에서 작업 범위 네 가장자리까지 남은 거리 중 가장 작은 값."""
    x, y = float(row["x_mm"]), float(row["y_mm"])
    (x0, x1), (y0, y1) = workspace["x"], workspace["y"]
    return min(x - x0, x1 - x, y - y0, y1 - y)


def check_errors() -> list[float]:
    values = ERROR_DX_MM + ERROR_DY_MM
    if any(v is None for v in values):
        report("없음", "ERROR_DX_MM, ERROR_DY_MM 5개씩")
        return []
    if not all(is_number(v, -MAX_ERROR_MM, MAX_ERROR_MM) for v in values):
        report("범위 밖", f"ERROR_DX_MM, ERROR_DY_MM는 ±{MAX_ERROR_MM:.0f} mm 안의 숫자 5개씩이어야 합니다")
        return []
    report("통과", "ERROR_DX_MM, ERROR_DY_MM 5개씩")
    return [math.hypot(dx, dy) for dx, dy in zip(ERROR_DX_MM, ERROR_DY_MM)]


def check_limit() -> None:
    if PASS_LIMIT_MM is None:
        report("없음", "PASS_LIMIT_MM (강사가 칠판에 적은 값)")
    elif is_number(PASS_LIMIT_MM, 0.0, MAX_ERROR_MM) and PASS_LIMIT_MM > 0:
        report("통과", "PASS_LIMIT_MM")
    else:
        report("범위 밖", "PASS_LIMIT_MM는 0보다 크고 200 이하인 mm 값이어야 합니다")


def show_trials(moves: list[dict], dist: list[float]) -> None:
    trials = moves[-5:]
    robot = read_json("robot.json")
    workspace = robot.get("workspace_mm") if robot else None
    print("        회  목표 X  목표 Y     ΔX     ΔY   거리  가장자리까지")
    for i, row in enumerate(trials):
        edge = f"{margin_mm(row, workspace):10.1f}" if workspace else "         -"
        print(
            f"        {i + 1}  {float(row['x_mm']):7.1f} {float(row['y_mm']):7.1f}"
            f" {ERROR_DX_MM[i]:6.1f} {ERROR_DY_MM[i]:6.1f} {dist[i]:6.1f} {edge}"
        )
    print(f"        ΔX 평균 {sum(ERROR_DX_MM) / 5:+.1f} mm  ΔY 평균 {sum(ERROR_DY_MM) / 5:+.1f} mm  최대 거리 {max(dist):.1f} mm")
    if PASS_LIMIT_MM is not None and is_number(PASS_LIMIT_MM, 0.0, MAX_ERROR_MM):
        over = sum(d > PASS_LIMIT_MM for d in dist)
        print(f"        통과 기준 {PASS_LIMIT_MM} mm를 넘은 회: {over}회")


def check_trials() -> None:
    moves = real_moves()
    ok = len(moves) >= 5
    report("통과" if ok else "없음", f"move_log.csv에 실습실 이동 5회 (지금 {len(moves)}회)")
    dist = check_errors()
    check_limit()
    if ok and dist:
        show_trials(moves, dist)


def check_home_pose() -> None:
    data = read_json("robot.json")
    home = data.get("home_joints_deg") if data else None
    if data is None:
        report("없음", "robot.json")
    elif isinstance(home, list) and len(home) == 6 and all(is_number(a, -360, 360) for a in home):
        report("통과", "robot.json의 홈 포즈(home_joints_deg 6개)")
    else:
        report("없음", "robot.json의 홈 포즈(home_joints_deg). python 1_save_home.py real로 저장하세요")


def check_group_files() -> None:
    for path in ("intrinsics.json", "T_tool_cam.json", "T_base_cam.json", "robot.json"):
        check_practice_false(path)
    check_home_pose()
    rows = read_rows(BASE_LOG)
    moves = real_moves()
    if rows and moves:
        same = abs(float(rows[-1]["x_mm"]) - float(moves[-1]["x_mm"])) < 0.15 and abs(float(rows[-1]["y_mm"]) - float(moves[-1]["y_mm"])) < 0.15
        print(f"        base_log.csv 마지막 줄과 마지막 이동 목표의 X, Y: {'같음' if same else '다름'}")


def main() -> None:
    if not Path("2_to_base.py").exists():
        raise SystemExit("code/D6 폴더에서 실행하세요. cd code/D6 다음에 python submit.py")
    print("실습 5 전에는 「남은 항목」이 나오는 것이 정상이다.")
    print("실습 1")
    check_json_numbers("intrinsics.json의 fx, fy, cx, cy", "intrinsics.json", ["fx", "fy", "cx", "cy"], 1e-6, 1e5)
    check_base_target()
    print("실습 2")
    report("통과" if Path("T_base_cam.json").exists() else "없음", "T_base_cam.json")
    show_check_moves(read_rows(BASE_LOG))
    print("실습 3")
    check_photo()
    report("통과" if real_moves() else "없음", "move_log.csv에 실습실 이동 1회 이상")
    print("실습 4")
    check_trials()
    print("실습 5")
    check_group_files()
    print("모두 통과" if failed == 0 else f"남은 항목 {failed}개")


if __name__ == "__main__":
    main()
