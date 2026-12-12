"""D8 실습 3·5 — 실습실 실행마다 손으로 잰 DO 켜진 시간(s)을 예상 시간과 나란히 captures/do_timing.csv에 저장한다.

실행: python 4_do_timing.py 27.9 28.4 27.6    실습실 완주 순서대로 잰 시간(s). 스톱워치나 I/O 화면 영상으로 DO가 켜진 때부터 꺼진 때까지 잰다
- pick_place_log.csv에서 실습실 완주 줄을 처음부터 순서대로 값에 짝지운다. 값이 더 많으면 멈춘다
- 실행할 때마다 do_timing.csv를 새로 쓴다. 값을 더 얻으면 앞의 값까지 모두 넣어 다시 실행한다
- 비율 = 잰 시간 ÷ 예상 시간(expected_do_on_s). 1보다 큰 만큼이 예상에 없던 가감속·기다림이다
"""

import csv
import sys
from pathlib import Path

PICK_LOG = Path("captures/pick_place_log.csv")
OUT = Path("captures/do_timing.csv")


def main() -> None:
    try:
        measured = [float(a) for a in sys.argv[1:]]
    except ValueError:
        raise SystemExit("값은 숫자(s)만 쓴다. 예: python 4_do_timing.py 27.9 28.4 27.6") from None
    if not measured:
        raise SystemExit("잰 시간(s)을 실습실 완주 순서대로 적으세요. 예: python 4_do_timing.py 27.9 28.4 27.6")
    if not all(0 < m < 120 for m in measured):
        raise SystemExit("잰 시간은 0보다 크고 120 s보다 짧아야 합니다. 단위가 초인지 보세요.")
    if not PICK_LOG.exists():
        raise SystemExit("captures/pick_place_log.csv가 없습니다. 실습실 실행(python 2_run_all.py real)을 먼저 하세요.")
    with PICK_LOG.open(encoding="utf-8", newline="") as f:
        runs = [r for r in csv.DictReader(f) if r["mode"] == "real" and r["completed"] == "true"]
    if len(measured) > len(runs):
        raise SystemExit(f"잰 값이 {len(measured)}개인데 실습실 완주 줄은 {len(runs)}개입니다.")
    OUT.parent.mkdir(exist_ok=True)
    rows = []
    for n, (r, m) in enumerate(zip(runs, measured), 1):
        expected = float(r["expected_do_on_s"])
        rows.append({"run": n, "time": r["time"], "expected_do_on_s": expected, "measured_s": m, "diff_s": round(m - expected, 2), "ratio": round(m / expected, 3)})
    with OUT.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print("회  예상 s  잰 s  차이 s  비율")
    for r in rows:
        print(f"{r['run']:2d}  {r['expected_do_on_s']:6.1f}  {r['measured_s']:4.1f}  {r['diff_s']:+6.2f}  {r['ratio']:.3f}")
    print(f"평균 비율 {sum(r['ratio'] for r in rows) / len(rows):.3f}  → {OUT.as_posix()}")


if __name__ == "__main__":
    main()
