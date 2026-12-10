"""D9 실습 2, 4 — 실행 기록을 정리한다: 완주 수, 멈춘 단계별 횟수, 멈춘 이유, 단계별 걸린 시간.

실행: python 2_summarize_log.py                     demo_log.csv (시연마다 따로)
      python 2_summarize_log.py ../D8/run_log.csv   D8 실행 기록 (시연 열이 없어 모드마다 따로)
- 완주 = 4단계를 끝까지 갔고, DO 확인이 「아니오」가 아니다. 연습은 DO 순서를 화면 출력으로 대신한다
- 시간은 결과가 「완주」인 회로 낸다(DO 확인 「아니오」인 회 포함). 멈춘 회는 뒤 단계 시간이 비어 있다
- 결과는 captures/summary_<파일 이름>.json에도 저장한다 (submit.py가 읽는다). 실패 사례(failure_case)는 처음 멈춘 회나 DO 순서가 틀린 회이고, 둘 다 없으면 가장 오래 걸린 회다
"""

import csv
import json
import sys
from collections import Counter  # Counter: 같은 값이 몇 번 나왔는지 세어 주는 도구
from pathlib import Path

STAGES = ("촬영", "검출", "좌표변환", "모션+DO")  # D8 2_run_all.py와 같은 순서


def load(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        maker = "D8 2_run_all.py" if path.name == "run_log.csv" else "1_demo.py"  # run_log.csv는 D8이, demo_log.csv는 1_demo.py가 쓴다
        raise SystemExit(f"{path.as_posix()} 파일이 없습니다. {maker}를 먼저 실행하세요.")
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows or "결과" not in rows[0]:
        raise SystemExit(f"{path.as_posix()} 파일에 결과 열이 없습니다. demo_log.csv나 run_log.csv를 주세요.")
    return rows


def summarize(name: str, rows: list[dict[str, str]]) -> dict:
    print(f"\n[{name}]  {len(rows)}회")
    # TODO(빈칸 1): 4단계를 끝까지 간 회의 결과 칸 값. run_log.csv의 결과 열을 열어 본다. 글자 값이라 따옴표로 감싼다.
    finished = [r for r in rows if r["결과"] == ____]
    done = [r for r in finished if r.get("DO 확인") != "아니오"]
    print(f"완주 {len(done)}/{len(rows)}")
    if len(done) < len(finished):
        print(f"  4단계는 끝났지만 DO 순서가 틀린 회 {len(finished) - len(done)}")

    stops = Counter(r["결과"] for r in rows)
    counts = []
    for i, s in enumerate(STAGES, 1):
        # TODO(빈칸 2): 결과 칸에 멈춘 단계가 「2단계 검출」처럼 적혀 있다. 단계 이름이 든 변수를 쓴다.
        counts.append(f"{i} {s} {stops[f'{i}단계 {____}']}")
    print("멈춘 단계: " + " · ".join(counts))

    reasons = Counter((r["결과"], r["멈춘 이유"]) for r in rows if r["결과"] != "완주")
    for (stage, reason), n in reasons.most_common():
        print(f"  {n}회  {stage}: {reason}")

    result = {
        "runs": len(rows),
        "finished": len(finished),
        "done": len(done),
        "results": dict(stops),
        "reasons": [{"result": st, "reason": why, "n": n} for (st, why), n in reasons.most_common()],
        "avg_s": {},
        "max_s": {},
        "slowest_stage": "",
        "failure_case": {},
    }
    stopped = [r for r in rows if r["결과"] != "완주" or r.get("DO 확인") == "아니오"]  # 멈춘 회와 DO 순서가 틀린 회
    if stopped:
        first = stopped[0]
        wrong_do = first["결과"] == "완주"
        result["failure_case"] = {"result": "DO 순서 틀림" if wrong_do else first["결과"], "reason": "4단계는 끝났지만 DO 확인이 「아니오」" if wrong_do else first["멈춘 이유"], "time": first.get("시각", "")}

    if not finished:
        print("완주한 회가 없어 단계별 시간을 내지 않습니다.")
        return result
    times = {s: [float(r[f"{s}_s"]) for r in finished] for s in STAGES}
    print("단계별 시간 (완주한 회, s): " + " · ".join(f"{s} 평균 {sum(v) / len(v):.1f} 최대 {max(v):.1f}" for s, v in times.items()))
    slow = max(times, key=lambda s: sum(times[s]))
    print(f"가장 오래 걸린 단계: {slow}")
    result["avg_s"] = {s: round(sum(v) / len(v), 2) for s, v in times.items()}
    result["max_s"] = {s: round(max(v), 2) for s, v in times.items()}
    result["slowest_stage"] = slow
    if not stopped:
        worst = max(finished, key=lambda r: sum(float(r[f"{s}_s"]) for s in STAGES))
        result["failure_case"] = {"result": "가장 오래 걸린 회", "reason": worst["멈춘 이유"], "time": worst.get("시각", "")}
    return result


def main() -> None:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("demo_log.csv")
    groups: dict[str, list[dict[str, str]]] = {}
    for r in load(path):
        name = f"시연 {r['시연']}  {r['모드']}" if "시연" in r else f"{path.name}  {r['모드']}"
        groups.setdefault(name, []).append(r)
    summary = {name: summarize(name, rows) for name, rows in groups.items()}
    out = Path("captures") / f"summary_{path.stem}.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
