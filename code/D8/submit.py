"""D8 제출 확인 — 오늘 낼 파일이 있는지 보고, 파일에서 읽은 값을 요약한다.

실행: python submit.py
카메라도 로봇도 쓰지 않는다. run_log.csv와 captures/ 안의 파일만 읽는다.
"""

import csv
import json
import re
from pathlib import Path

PRACTICE4_START = "15:00"  # 시간표의 실습 4 시작 시각. 실습실 줄을 실습 3 / 실습 5 로 나누는 데만 쓴다
PRACTICE5_START = "16:05"  # 시간표가 바뀌면 이 두 값을 고친다
STAGES = ("촬영", "검출", "좌표변환", "모션+DO")
left = 0


def read_csv(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def is_num(text: str | None, low: float, high: float) -> bool:
    try:
        return low <= float(text) <= high
    except (TypeError, ValueError):
        return False


def check(label: str, found: bool, in_range: bool = True) -> None:
    """파일이 없으면 「없음」, 값이 숫자가 아니거나 가능한 범위 밖이면 「범위 밖」."""
    global left
    status = "없음" if not found else "통과" if in_range else "범위 밖"
    left += status != "통과"
    print(f"  {status:<4} {label}")


def times_ok(rows: list[dict[str, str]]) -> bool:
    return all(is_num(r.get(f"{s}_s"), 0, 600) for r in rows for s in STAGES)


def averages(rows: list[dict[str, str]]) -> list[float]:
    return [sum(float(r[f"{s}_s"]) for r in rows) / len(rows) for s in STAGES]


def row_ok(r: dict[str, str]) -> bool:
    """경유점 번호는 1~6, 2번 Z와 예상 합계는 숫자."""
    return all(is_num(r[k], 1, 6) for k in ("do_on_waypoint", "do_off_waypoint")) and is_num(r["grip_z_mm"], 0, 1500) and is_num(r["expected_total_s"], 0, 600)


def lesson1(pick: list[dict[str, str]]) -> None:
    print("\n[실습 1] 연습 그리퍼로 실행")
    rows = [r for r in pick if r["mode"] == "practice" and r["completed"] == "true"]
    check("captures/pick_place_log.csv에 연습 완주 줄", bool(rows))
    if rows:
        r = rows[0]  # 실습 1에서 처음 완주한 줄. 뒤 실습의 장면·60 mm 실행 줄은 우리 조 경로가 아니다
        ok = row_ok(r) and is_num(r["expected_do_on_s"], 0, 600)
        check("DO 켠·끈 경유점 번호(1~6), 2번 Z, DO 켜져 있을 예상 시간", True, ok)
        if ok:
            print(f"    첫 연습 완주 줄: DO 켬 {r['do_on_waypoint']}번, 끔 {r['do_off_waypoint']}번, 2번 Z {float(r['grip_z_mm']):.1f} mm, DO 켜져 있을 예상 {float(r['expected_do_on_s']):.1f} s")


def lesson2(log: list[dict[str, str]], pick: list[dict[str, str]]) -> None:
    print("\n[실습 2] 연습 장면 0~4 통합 실행")
    last = {r["장면"]: r for r in log if r["모드"] == "연습" and r["결과"] == "완주"}
    rows = [last[s] for s in "01234" if s in last]
    check("run_log.csv에 연습 장면 0~4 완주 줄 5개", len(rows) == 5)
    if len(rows) == 5:
        check("단계별 시간 숫자(0~600 s)", True, times_ok(rows))
        if times_ok(rows):
            avg = averages(rows)
            print("    5장면 평균: " + " / ".join(f"{s} {a:.1f}" for s, a in zip(STAGES, avg)) + f" s   가장 오래 걸린 단계: {STAGES[avg.index(max(avg))]}")
            practice = [r for r in pick if r["mode"] == "practice" and r["completed"] == "true"]
            if practice:
                print(f"    실습실 1회 예상: {sum(avg[:3]) + float(practice[0]['expected_total_s']) + 1.0:.1f} s")


def lesson3(log: list[dict[str, str]], pick: list[dict[str, str]]) -> None:
    print("\n[실습 3] 실습실 3회 완주")
    real = [r for r in log if r["모드"] == "실습실" and r["시각"][11:16] < PRACTICE4_START]
    check("run_log.csv에 실습실 완주 3회 이상", len([r for r in real if r["결과"] == "완주"]) >= 3)
    runs = [r for r in pick if r["mode"] == "real" and r["completed"] == "true"]
    check("pick_place_log.csv에 실습실 완주 줄 3개 이상", len(runs) >= 3)
    ok = all(row_ok(r) for r in runs)
    check("회별 2번 Z, 예상 합계, DO 켠·끈 경유점 번호", bool(runs), ok)
    for r in runs if ok else []:
        print(f"    {r['time'][11:16]}  물체 X {float(r['object_x_mm']):.0f} Y {float(r['object_y_mm']):.0f}  2번 Z {float(r['grip_z_mm']):.1f}  예상 합계 {float(r['expected_total_s']):.1f} s  DO 켬 {r['do_on_waypoint']}번 끔 {r['do_off_waypoint']}번")
    for n in (1, 2, 3):
        check(f"captures/io_screen_{n}.jpg (I/O 화면에서 DO가 켜진 사진, png도 가능)", any(Path(f"captures/io_screen_{n}{e}").exists() for e in (".jpg", ".jpeg", ".png")))


def place_restored(place: dict) -> bool:
    """연습 place.json(practice true)이 D7 0_make_sample.py가 만드는 값(X 680.0, Y 260.0)으로 돌아왔는가. 실습실 값 파일은 0_make_sample.py가 덮어쓰지 않으므로 따지지 않는다."""
    return place.get("practice") is not True or (place.get("x_mm"), place.get("y_mm")) == (680.0, 260.0)


def lesson4(log: list[dict[str, str]], pick: list[dict[str, str]]) -> None:
    print("\n[실습 4] 일부러 망가뜨리고 멈춘 단계 찾기")
    for stage in ("2단계", "3단계", "4단계"):
        check(f"run_log.csv에 연습 {stage} 멈춤 줄", any(r["모드"] == "연습" and r["결과"].startswith(stage) for r in log))
    check("run_log.csv에 「같은 자리」로 멈춘 줄 (거리 30 mm)", any("같은 자리" in r["멈춘 이유"] for r in log))
    near = [r for r in pick if r["completed"] == "true" and abs(((float(r["object_x_mm"]) - float(r["place_x_mm"])) ** 2 + (float(r["object_y_mm"]) - float(r["place_y_mm"])) ** 2) ** 0.5 - 60) < 1.0]
    check("pick_place_log.csv에 놓을 곳과 60 mm 떨어진 완주 줄", bool(near))
    d5, place = Path("../D5/2_pick_target.py"), Path("../D7/place.json")
    target = re.search(r"^TARGET\s*=\s*(\d+)\b", d5.read_text(encoding="utf-8"), re.MULTILINE) if d5.exists() else None
    check("되돌림: D5 TARGET이 망가뜨린 값 9가 아닌 정수", d5.exists(), target is not None and int(target.group(1)) != 9)
    check("되돌림: D6 T_base_cam.json", Path("../D6/T_base_cam.json").exists())
    check("되돌림: D7 place.json y_mm가 -400이 아님", place.exists(), place.exists() and json.loads(place.read_text(encoding="utf-8")).get("y_mm") != -400)
    check("되돌림: D7 place.json이 연습 값(X 680.0, Y 260.0)", place.exists(), place.exists() and place_restored(json.loads(place.read_text(encoding="utf-8"))))


def lesson5(log: list[dict[str, str]], pick: list[dict[str, str]]) -> None:
    print("\n[실습 5] 실행 기록 정리와 결과 보고")
    real = [r for r in log if r["모드"] == "실습실" and not PRACTICE4_START <= r["시각"][11:16] < PRACTICE5_START]
    check("run_log.csv에 실습실 줄", bool(real))
    check("실습 5의 `real` 재실행 줄 (시각 16:05 이후)", any(r["시각"][11:16] >= PRACTICE5_START for r in real))
    for mode in ("실습실", "연습"):
        rows = [r for r in real if r["결과"] == "완주"] if mode == "실습실" else [r for r in log if r["모드"] == "연습" and r["결과"] == "완주"]
        if rows and times_ok(rows):
            print(f"    {mode} 평균 (s, 완주 {len(rows)}회): " + " / ".join(f"{s} {a:.1f}" for s, a in zip(STAGES, averages(rows))))
    stops = [r for r in real if r["결과"] != "완주"]
    print(f"    실습실 완주 {len(real) - len(stops)}회, 멈춤 {len(stops)}회" + "".join(f"\n      {r['시각'][11:16]}  {r['결과']}: {r['멈춘 이유']}" for r in stops))
    do_ok = [r["do_on_waypoint"] == "2" and r["do_off_waypoint"] == "5" for r in pick if r["mode"] == "real" and r["completed"] == "true"]
    print(f"    실습실 완주 중 DO가 2번에서 켜지고 5번에서 꺼진 횟수: {sum(do_ok)}/{len(do_ok)}")


def main() -> None:
    log = read_csv(Path("run_log.csv"))
    pick = read_csv(Path("captures/pick_place_log.csv"))
    check("run_log.csv", bool(log))
    check("captures/pick_place_log.csv", bool(pick))
    lesson1(pick)
    lesson2(log, pick)
    lesson3(log, pick)
    lesson4(log, pick)
    lesson5(log, pick)
    print("\n모두 통과" if left == 0 else f"\n남은 항목 {left}개")


if __name__ == "__main__":
    main()
