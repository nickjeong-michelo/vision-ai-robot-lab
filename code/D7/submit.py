"""D7 제출 확인 — 오늘 낼 파일이 있는지 보고, 눈으로 보거나 자로 잰 값을 넣는다.

실행: python submit.py
실습 4, 5가 끝나면 아래 변수를 채우고 실행한다. 카메라와 로봇은 쓰지 않고 파일만 읽는다.
"""

import csv
import json
import re
from pathlib import Path

# 실습 4: 5회 완주마다 끝단을 옆에서 눈으로 보고 True / False를 넣는다. 회 순서대로 5개씩.
# 2번(집는 높이)에서 끝단이 물체 바로 위였나, 5번(놓는 높이)에서 놓을 곳 바로 위였나. 예: [True, True, False, True, True]
AT_PICK_OK = [None, None, None, None, None]
AT_PLACE_OK = [None, None, None, None, None]
# 실습 5: 줄자로 잰 높이(mm). 물체 높이는 base_target.json의 z_mm에서 작업대 면 Z를 구할 때 쓴다
OBJECT_HEIGHT_MM = None
HIGHEST_ITEM_MM = None  # 작업대 위 가장 높은 물건의 높이

D6 = Path("../D6")
PATH_LOG = Path("captures") / "path_log.csv"
PRACTICE_SETTINGS = {"SAFE_Z_MM": 200.0, "DOWN_MM": 20.0, "TRAVEL_MM_S": 20.0, "NEAR_MM_S": 20.0}
MAX_ABS_MM = 3000.0  # 로봇 팔이 닿을 수 있는 거리보다 충분히 큰 값. 이보다 크면 잘못 넣은 것으로 본다
MAX_HEIGHT_MM = 1000.0

failed = 0


def report(state: str, label: str) -> None:
    global failed
    if state != "통과":
        failed += 1
    print(f"  {state:<5} {label}")


def read_json(path: Path) -> dict | None:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def is_number(value: object, low: float, high: float) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and low <= value <= high


def complete_runs(mode: str) -> list[dict]:
    """path_log.csv에서 경유점 6개를 모두 지난 실행만 순서대로 모은다."""
    if not PATH_LOG.exists():
        return []
    with PATH_LOG.open(encoding="utf-8", newline="") as f:
        return [r for r in csv.DictReader(f) if r["mode"] == mode and r["reached"] == "6"]


def check_runs(label: str, runs: list[dict], need: int) -> None:
    report("통과" if len(runs) >= need else "없음", f"{label} (지금 {len(runs)}회, 필요 {need}회)")


def check_place() -> None:
    place = read_json(Path("place.json"))
    if place is None:
        report("없음", "place.json")
    elif not all(is_number(place.get(k), -MAX_ABS_MM, MAX_ABS_MM) for k in ("x_mm", "y_mm", "z_mm")):
        report("범위 밖", "place.json의 x_mm, y_mm, z_mm가 숫자가 아니거나 너무 큽니다")
    elif place.get("practice") is not False:
        report("연습", "place.json: 연습 파일입니다(practice가 false가 아님). 실습실 장비로 1_save_place.py를 실행해야 통과합니다")
    else:
        report("통과", "place.json (실습실 값)")


def check_photo() -> None:
    found = [p for p in Path("captures").glob("place_photo.*") if p.suffix.lower() in (".jpg", ".jpeg", ".png")]
    report("통과" if found else "없음", "captures/place_photo.jpg (끝단이 놓을 곳 위에 멈춘 사진)")


def show_segments(run: dict) -> None:
    times = " ".join(f"{i}번 {run[f't{i}_s']}" for i in range(1, 7))
    print(f"        구간별 실제 시간(s): {times}")
    print(f"        2~6번 합계 예상 {run['expected_total_s']} s, 실제 {run['actual_total_s']} s")


def check_flags() -> bool:
    values = AT_PICK_OK + AT_PLACE_OK
    if any(v is None for v in values):
        report("없음", "AT_PICK_OK, AT_PLACE_OK 5개씩")
        return False
    if not all(isinstance(v, bool) for v in values):
        report("범위 밖", "AT_PICK_OK, AT_PLACE_OK는 True 또는 False 5개씩이어야 합니다")
        return False
    report("통과", "AT_PICK_OK, AT_PLACE_OK 5개씩")
    return True


def show_trials(trials: list[dict]) -> None:
    print("        회  물체 X  물체 Y  2번 위  5번 위  예상 합계  실제 합계")
    for i, r in enumerate(trials):
        print(
            f"        {i + 1}  {float(r['object_x_mm']):7.1f} {float(r['object_y_mm']):7.1f}"
            f"  {'○' if AT_PICK_OK[i] else '×':>5}  {'○' if AT_PLACE_OK[i] else '×':>5}"
            f"  {r['expected_total_s']:>8}  {r['actual_total_s']:>8}"
        )
    print(f"        평균: 예상 합계 {sum(float(r['expected_total_s']) for r in trials) / 5:.1f} s  실제 합계 {sum(float(r['actual_total_s']) for r in trials) / 5:.1f} s")


def read_settings() -> dict[str, float]:
    text = Path("2_move_path.py").read_text(encoding="utf-8") if Path("2_move_path.py").exists() else ""
    found = {k: re.search(rf"^{k} = ([0-9.]+)", text, re.M) for k in PRACTICE_SETTINGS}
    return {k: float(m.group(1)) for k, m in found.items() if m}


def check_settings() -> None:
    settings = read_settings()
    robot = read_json(D6 / "robot.json") or {}
    z_high = (robot.get("workspace_mm") or {}).get("z", [None, None])[1]
    speed_max = robot.get("speed_max_mm_s")
    if len(settings) < 4 or not all(v > 0 for v in settings.values()):
        report("없음", "2_move_path.py 맨 위 조 설정 4개가 0보다 큰 숫자여야 합니다")
        return
    ok = (not is_number(z_high, 0, 1e5) or settings["SAFE_Z_MM"] <= z_high) and (
        not is_number(speed_max, 0, 1e5) or max(settings["TRAVEL_MM_S"], settings["NEAR_MM_S"]) <= speed_max
    )
    report("통과" if ok else "범위 밖", "조 설정 4개 (SAFE_Z_MM이 작업 범위 Z 위쪽 끝 이하, 속도가 상한 이하)")
    for k, practice in PRACTICE_SETTINGS.items():
        print(f"        {k:<12} 연습 {practice:6.1f}  우리 조 {settings[k]:6.1f}")


def check_heights() -> None:
    if OBJECT_HEIGHT_MM is None or HIGHEST_ITEM_MM is None:
        report("없음", "OBJECT_HEIGHT_MM, HIGHEST_ITEM_MM (줄자로 잰 값)")
    elif not (is_number(OBJECT_HEIGHT_MM, 0, MAX_HEIGHT_MM) and is_number(HIGHEST_ITEM_MM, 0, MAX_HEIGHT_MM)):
        report("범위 밖", f"OBJECT_HEIGHT_MM, HIGHEST_ITEM_MM는 0~{MAX_HEIGHT_MM:.0f} mm 숫자여야 합니다")
    else:
        report("통과", "OBJECT_HEIGHT_MM, HIGHEST_ITEM_MM")
        base = read_json(D6 / "base_target.json")
        if base and is_number(base.get("z_mm"), -MAX_ABS_MM, MAX_ABS_MM):
            table_z = base["z_mm"] - OBJECT_HEIGHT_MM
            print(f"        작업대 면 Z {table_z:.1f} mm, 가장 높은 물건 윗면 Z {table_z + HIGHEST_ITEM_MM:.1f} mm")


def main() -> None:
    if not Path("submit.py").exists():
        raise SystemExit("터미널이 code/D7 폴더가 아닙니다. cd code/D7로 옮긴 뒤 다시 실행하세요.")
    real, practice = complete_runs("real"), complete_runs("practice")
    print("실습 1")
    check_place()
    print("실습 2")
    check_runs("path_log.csv에 연습 로봇 완주", practice, 1)
    print("실습 3")
    check_runs("path_log.csv에 실습실 로봇 완주", real, 1)
    check_photo()
    if real:
        show_segments(real[0])
    print("실습 4")
    check_runs("path_log.csv에 실습실 로봇 완주(실습 3의 1회 + 5회)", real, 6)
    if check_flags() and len(real) >= 6:
        show_trials(real[1:6])
    print("실습 5")
    check_settings()
    check_heights()
    check_runs("path_log.csv에 실습실 로봇 완주(위 6회 + 조 설정 1회)", real, 7)
    if len(real) >= 7:
        print(f"        조 설정으로 돈 1회: 예상 {real[6]['expected_total_s']} s, 실제 {real[6]['actual_total_s']} s")
    print("모두 통과" if failed == 0 else f"남은 항목 {failed}개")


if __name__ == "__main__":
    main()
