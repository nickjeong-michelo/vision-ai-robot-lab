"""D9 제출 확인 — 오늘 낼 파일이 있는지 보고, 파일에서 읽은 값을 요약한다.

실행: python submit.py
카메라도 로봇도 쓰지 않는다. demo_log.csv, captures/summary_*.json과 D8, D6 폴더의 파일만 읽는다.
"""

import csv
import json
import math
import re
from pathlib import Path

STAGES = ("촬영", "검출", "좌표변환", "모션+DO")
D8 = Path("../D8")
left = 0


def runs_per_demo() -> int:
    match = re.search(r"^DEMO_RUNS\s*=\s*(\d+)", Path("1_demo.py").read_text(encoding="utf-8"), re.M)
    return int(match.group(1)) if match else 5


def read_csv(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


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


def total_s(row: dict[str, str]) -> float:
    return sum(float(row[f"{s}_s"]) for s in STAGES)


def times_ok(rows: list[dict[str, str]]) -> bool:
    return all(is_num(r.get(f"{s}_s"), 0, 600) for r in rows for s in STAGES)


def latest_group(rows: list[dict[str, str]], mode: str) -> list[dict[str, str]]:
    """demo_log.csv에서 그 모드의 가장 최근 시연(시작 시각이 가장 늦은 묶음)."""
    demos = sorted({r["시연"] for r in rows if r["모드"] == mode})
    return [r for r in rows if r["모드"] == mode and r["시연"] == demos[-1]] if demos else []


def lesson1(demo: list[dict[str, str]], n: int) -> None:
    print("\n[실습 1] 연습 연속 시연과 한 회 시간")
    group = latest_group(demo, "연습")
    check(f"demo_log.csv에 연습 시연 {n}회 이상", len(group) >= n)
    done = [r for r in group if r["결과"] == "완주"]
    check("연습 완주 회의 단계별 시간 숫자(0~600 s)", bool(done), times_ok(done))
    for r in group if times_ok(done) else []:
        print(f"    {r['회']}회  장면 {r['장면']}  {r['결과']}" + (f"  합 {total_s(r):.1f} s" if r["결과"] == "완주" else ""))
    log = read_csv(D8 / "run_log.csv")
    real = sorted((r for r in log if r["모드"] == "실습실" and r["결과"] == "완주"), key=lambda r: r["시각"])[:3]
    check("../D8/run_log.csv에 실습실 완주 3회 (장면 과제)", len(real) == 3, len(real) == 3 and times_ok(real))
    if len(real) == 3 and times_ok(real):
        mean = sum(total_s(r) for r in real) / 3
        avg = {s: sum(float(r[f"{s}_s"]) for r in real) / 3 for s in STAGES}
        slow = max(avg, key=avg.get)
        print(f"    한 회 평균 {mean:.1f} s,  {n}회 예상 {mean * n:.1f} s,  가장 오래 걸린 단계 {slow} {avg[slow]:.1f} s ({avg[slow] / mean:.0%})")


def lesson2() -> None:
    print("\n[실습 2] D8 기록 정리")
    summary = read_json(Path("captures/summary_run_log.json"))
    check("captures/summary_run_log.json (python 2_summarize_log.py ../D8/run_log.csv)", bool(summary))
    for name, g in summary.items():
        if "실습실" in name:
            stops = {k: v for k, v in g["results"].items() if k != "완주"}
            print(f"    {name}: {g['runs']}회, 완주 {g['done']}, 멈춤 {stops or '없음'}")


def spots_ok(real: list[dict[str, str]]) -> tuple[bool, str]:
    """물체 자리: 작업 범위 안, 놓을 곳에서 50 mm 이상, 서로 10 mm 초과."""
    ws = read_json(Path("../D6/robot.json")).get("workspace_mm", {})
    try:
        pts = [(float(r["object_x_mm"]), float(r["object_y_mm"])) for r in real]
        place = (float(real[0]["place_x_mm"]), float(real[0]["place_y_mm"]))
        inside = all(ws["x"][0] <= x <= ws["x"][1] and ws["y"][0] <= y <= ws["y"][1] for x, y in pts)
    except (KeyError, TypeError, ValueError, IndexError):
        return False, "../D6/robot.json의 workspace_mm나 pick_place_log.csv 값을 읽지 못했습니다"
    far = all(math.dist(p, place) >= 50 for p in pts)
    apart = all(math.dist(a, b) > 10 for i, a in enumerate(pts) for b in pts[i + 1 :])
    return inside and far and apart, f"작업 범위 안 {inside} · 놓을 곳에서 50 mm 이상 {far} · 서로 10 mm 초과 {apart}"


def lesson3(demo: list[dict[str, str]], n: int) -> None:
    print("\n[실습 3] 실습실 연속 시연")
    group = latest_group(demo, "실습실")
    check("demo_log.csv에 실습실 시연", bool(group))
    if group and len(group) < n:
        print(f"  참고 실습실 시연 {len(group)}/{n}회만 있다. 비상정지로 빠진 회는 강사 확인에서 말로 알린다")
    done = sum(r["결과"] == "완주" for r in group)
    picks = [r for r in read_csv(D8 / "captures/pick_place_log.csv") if r["mode"] == "real" and r["completed"] == "true"]
    real = picks[-done:] if done else []
    check("../D8/captures/pick_place_log.csv에 실습실 완주 회의 물체 자리", bool(real) and len(picks) >= done)
    if real:
        ok, detail = spots_ok(real)
        check(f"물체 자리 {len(real)}곳: {detail}", True, ok)


def lesson4() -> None:
    print("\n[실습 4] 시연 기록 정리와 실패 사례")
    summary = read_json(Path("captures/summary_demo_log.json"))
    check("captures/summary_demo_log.json (python 2_summarize_log.py)", bool(summary))
    real = [g for name, g in summary.items() if "실습실" in name]
    check("실습실 시연 묶음", bool(real))
    if real:
        g = real[-1]
        case = g.get("failure_case") or {}
        check("failure_case (실패 사례 1장의 시각·결과·멈춘 이유)", bool(case))
        stops = " · ".join(f"{k} {v}" for k, v in g["results"].items() if k != "완주")
        print(f"    완주 {g['done']}/{g['runs']}  DO 순서 틀린 회 {g['finished'] - g['done']}  멈춘 단계: {stops or '없음'}  가장 오래 걸린 단계: {g['slowest_stage'] or '없음'}")
        if case:
            print(f"    실패 사례: {case['time']}  {case['result']}  {case['reason']}")


def main() -> None:
    n = runs_per_demo()
    demo = read_csv(Path("demo_log.csv"))
    check("demo_log.csv", bool(demo))
    lesson1(demo, n)
    lesson2()
    lesson3(demo, n)
    lesson4()
    print("\n모두 통과" if left == 0 else f"\n남은 항목 {left}개")


if __name__ == "__main__":
    main()
