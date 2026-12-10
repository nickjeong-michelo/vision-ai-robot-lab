"""D4 제출 확인 — 오늘 낼 파일이 있는지 보고, 파일에서 읽은 값을 요약한다.

실행: python submit.py   (code/D4 폴더에서. 연습(sample 폴더)의 dataset, model.pt, train_log.csv, results는 읽지 않고 세지 않는다)
- 손으로 적거나 재서 넣을 값은 없다. 모든 값은 스크립트가 저장한 파일에서 읽는다.
- 실습마다 항목이 「통과」인지 본다. 마지막 줄이 「모두 통과」면 강사에게 보여 준다.
"""

import csv
import json
import re
from pathlib import Path

GPU_MEMORY_MIN_MIB = 8000  # 제공 코드를 시험한 GPU 메모리. 이보다 작으면 BATCH를 강사에게 묻는다
THRESHOLDS = ["0.3", "0.5", "0.9"]
missing = []


def check(label, ok, detail="", fail="없음"):
    """항목 하나를 출력하고, 통과가 아니면 남은 항목에 넣는다."""
    print(f"  {'통과' if ok else fail}  {label}{'  ' + detail if detail else ''}")
    if not ok:
        missing.append(label)


def read_text(path):
    """파워셸의 > 로 저장한 UTF-16 파일도 읽는다."""
    raw = path.read_bytes()
    return raw.decode("utf-16") if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else raw.decode("utf-8", errors="replace")


def read_csv(path):
    if not path.exists():
        return []
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def lab1():
    print("실습 1")
    path = Path("gpu_check.txt")
    text = read_text(path) if path.exists() else ""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    check("gpu_check.txt (nvidia-smi 출력)", re.search(r"CUDA (UMD )?Version", text) is not None)
    torch_line = lines[-1] if lines else ""
    check("확인 명령 출력이 True로 끝난다", torch_line.endswith("True"), torch_line, "범위 밖" if torch_line else "없음")
    memory = re.search(r"(\d+)\s*MiB\s*/\s*(\d+)\s*MiB", text)
    if memory:
        used, total = int(memory[1]), int(memory[2])
        note = "BATCH 2로 시작해도 된다" if total >= GPU_MEMORY_MIN_MIB else "강사에게 BATCH를 묻는다"
        print(f"      GPU 메모리: 쓰는 양 {used} MiB / 전체 {total} MiB ({GPU_MEMORY_MIN_MIB} MiB 기준: {note})")


def lab2():
    print("실습 2")
    report = read_json(Path("dataset/export_report.json"))
    check("dataset/export_report.json", bool(report))
    if not report:
        return
    train, val = report["train_photos"], report["val_photos"]
    check("학습용과 검증용 사진이 모두 1장 이상", train >= 1 and val >= 1, f"학습 {train}장, 검증용 {val}장", "범위 밖")
    for k, c in report["classes"].items():
        ok = c["train"] >= 1 and c["val"] >= 1
        check(f"클래스 {k} {c['name']}: 학습용과 검증용 1개 이상", ok, f"학습 {c['train']}개, 검증용 {c['val']}개", "범위 밖")
    print(f"      뺀 사진 {len(report['skipped'])}장")
    for s in report["skipped"]:
        print(f"      {s['shot']}: {s['reason']}")


def lab3():
    print("실습 3")
    path = Path("model.pt")
    mb = path.stat().st_size / 1e6 if path.exists() else 0
    check("model.pt (1 MB 이상)", mb >= 1, f"{mb:.0f} MB" if path.exists() else "", "없음" if not path.exists() else "범위 밖")
    rows = read_csv(Path("train_log.csv"))
    losses = [float(r["loss"]) for r in rows]
    seconds = [float(r["seconds"]) for r in rows]
    ok = len(rows) == 10 and all(x > 0 for x in losses)
    check("train_log.csv (10바퀴, 손실 > 0)", ok, f"{len(rows)}바퀴" if rows else "", "범위 밖" if rows else "없음")
    if losses:
        print(f"      바퀴마다 손실: {', '.join(f'{x:.3f}' for x in losses)}")
        print(f"      1→{len(losses)}바퀴 {100 * (1 - losses[-1] / losses[0]):.0f}% 줄었다, 학습 {sum(seconds) / 60:.1f}분")


def read_summary(folder):
    """results 폴더의 summary.txt에서 네 수와 마스크 평균 IoU를 읽는다. 없으면 None."""
    path = Path(folder) / "summary.txt"
    if not path.exists():
        return None
    text = path.read_text(encoding="utf-8")
    counts = re.search(r"정검출 (\d+), 오분류 (\d+), 미검출 (\d+), 오검출 (\d+)", text)
    truth = re.search(r"정답 물체 (\d+)개", text)
    iou = re.search(r"평균 IoU ([0-9.]+)", text)
    if not (counts and truth):
        return None
    correct, confused, missed, false = (int(x) for x in counts.groups())
    mean_iou = float(iou[1]) if iou else None
    return {"correct": correct, "confused": confused, "missed": missed, "false": false, "truth": int(truth[1]), "iou": mean_iou}


def ratio(num, den):
    return f"{num / den:.2f}" if den else "—"


def summary_ok(s):
    consistent = s["correct"] + s["confused"] + s["missed"] == s["truth"]
    return consistent and (s["iou"] is None or 0 <= s["iou"] <= 1)


def lab4():
    print("실습 4")
    s = read_summary("results") or read_summary("results_0.5")
    check("results/summary.txt (실습 5 뒤에는 results_0.5/summary.txt)", s is not None)
    if s is None:
        return
    check("정검출 + 오분류 + 미검출 = 정답 물체 수, IoU 0~1", summary_ok(s), "", "범위 밖")
    print(f"      정검출 {s['correct']}, 오분류 {s['confused']}, 미검출 {s['missed']}, 오검출 {s['false']}, 마스크 평균 IoU {s['iou']}")


def lab5():
    print("실습 5")
    found = {}
    for t in THRESHOLDS:
        s = read_summary(f"results_{t}")
        check(f"results_{t}/summary.txt", s is not None and summary_ok(s), "", "없음" if s is None else "범위 밖")
        if s:
            found[t] = s
    if len(found) == 3:
        check("세 문턱의 정답 물체 수가 같다", len({s["truth"] for s in found.values()}) == 1, "", "범위 밖")
    source = Path("detector.py").read_text(encoding="utf-8") if Path("detector.py").exists() else ""
    check("detector.py의 SCORE_MIN을 0.5로 되돌렸다", re.search(r"^SCORE_MIN = 0\.5\b", source, re.M) is not None, "", "범위 밖")
    extra = read_summary("results_0.7")
    if extra:
        found["0.7"] = extra
    if found:
        print("      SCORE_MIN  정검출 오분류 미검출 오검출  정밀도 재현율")
    for t, s in sorted(found.items()):
        precision = ratio(s["correct"], s["correct"] + s["confused"] + s["false"])
        recall = ratio(s["correct"], s["correct"] + s["confused"] + s["missed"])
        print(f"      {t:>9}  {s['correct']:>5} {s['confused']:>5} {s['missed']:>5} {s['false']:>5}  {precision:>6} {recall:>6}")


if __name__ == "__main__":
    lab1()
    lab2()
    lab3()
    lab4()
    lab5()
    print("모두 통과" if not missing else f"남은 항목 {len(missing)}개")
