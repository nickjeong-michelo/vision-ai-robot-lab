"""D9 단계 시간 측정 — 단계마다 새 프로세스로 돌리던 방식(D8 run_stage)과 상주 프로세스(stage_worker.py)를 같은 장면으로 N번씩 잰다.

실행: code/D9에서  python bench_stages.py            (검출만. 카메라 없이 된다. D5/captures의 scene_color.png, scene_depth.tiff와 D5/model.pt가 있어야 한다)
      python bench_stages.py camera     (촬영도 잰다. 카메라를 연결하고 Mech-Eye Viewer 연결을 끊는다. 물체는 그대로 둔다)
      python bench_stages.py runs=10    (횟수. 기본 5)
- 로봇은 움직이지 않는다. 촬영은 recapture.py와 같은 일(Enter 없이 장면 찍기)이다
- 「준비 시간 나누기」는 새 프로세스 하나가 시작부터 검출 끝까지 어디서 시간을 쓰는지 잰다(병목 원인)
결과: captures/bench_stages.csv (mode, stage, run, seconds), captures/bench_breakdown.csv, 화면에 단계별 평균·최소·최대
"""

import csv
import importlib.util
import json
import statistics
import subprocess
import sys
import time
from pathlib import Path

from stage_worker import Worker

HERE = Path(__file__).resolve().parent
CODE = HERE.parent
D5 = CODE / "D5"
OUT = HERE / "captures"

# 새 프로세스 하나의 시간 나누기. 앱이 검출 단계마다 새로 켜던 일과 같다
BREAKDOWN = r"""
import json, sys, time
t0 = time.perf_counter(); marks = {}
import numpy, cv2
marks["numpy·cv2 불러오기"] = time.perf_counter()
import torch, torchvision
marks["torch·torchvision 불러오기"] = time.perf_counter()
sys.path.insert(0, "."); import detector
dev = detector.device()
marks["GPU 장치 준비"] = time.perf_counter()
model, _ = detector.load_model(dev)
marks["model.pt 읽기"] = time.perf_counter()
img = cv2.imread("captures/scene_color.png")
detector.detect(model, img, dev)
marks["첫 검출(GPU 데우기 포함)"] = time.perf_counter()
detector.detect(model, img, dev)
marks["두 번째 검출(계산만)"] = time.perf_counter()
try:
    import mecheye.area_scan_3d_camera
    marks["카메라 SDK 불러오기"] = time.perf_counter()
except ImportError:
    pass
prev, out = t0, {}
for k, v in marks.items():
    out[k] = v - prev; prev = v
print(json.dumps(out, ensure_ascii=False))
"""


def load_run_all():
    spec = importlib.util.spec_from_file_location("bench_run_all", CODE / "D8" / "2_run_all.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def stages(camera: bool) -> list[tuple[str, list[str], list[Path]]]:
    scene = [D5 / "captures" / "scene_color.png", D5 / "captures" / "scene_depth.tiff"]
    plan = [("촬영", ["../D9/recapture.py"], scene)] if camera else []
    return plan + [
        ("검출(목표 하나)", ["2_pick_target.py"], [D5 / "target.json"]),
        ("검출(전체 계획)", ["../D9/detect_all.py"], [D5 / "captures" / "plan" / "plan.json"]),
    ]


def timed(fn) -> tuple[float, str]:
    start = time.perf_counter()
    reason = fn()
    return time.perf_counter() - start, reason


def main() -> None:
    args = sys.argv[1:]
    camera = "camera" in args
    runs = next((int(a.split("=")[1]) for a in args if a.startswith("runs=")), 5)
    for need in (D5 / "model.pt", D5 / "captures" / "scene_color.png", D5 / "captures" / "scene_depth.tiff"):
        if not need.exists() and not (camera and need.suffix != ".pt"):
            raise SystemExit(f"{need.as_posix()}가 없습니다. D5에서 model.pt를 두고 python 1_capture_scene.py로 장면을 먼저 찍으세요.")
    OUT.mkdir(exist_ok=True)
    rows = []

    print(f"[준비 시간 나누기] 새 프로세스 {runs}번")
    parts = []
    for i in range(runs):
        res = subprocess.run([sys.executable, "-c", BREAKDOWN], cwd=D5, capture_output=True, text=True, encoding="utf-8")
        if res.returncode:
            raise SystemExit(res.stderr.strip().splitlines()[-1])
        parts.append(json.loads(res.stdout.strip().splitlines()[-1]))
    with open(OUT / "bench_breakdown.csv", "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["run", *parts[0]])
        writer.writerows([[i + 1, *(round(v, 2) for v in p.values())] for i, p in enumerate(parts)])
    for key in parts[0]:
        values = [p[key] for p in parts]
        print(f"  {key:24s} 평균 {statistics.mean(values):6.2f}s  (최소 {min(values):.2f}, 최대 {max(values):.2f})")

    run_all = load_run_all()
    print(f"\n[고치기 전] 단계마다 새 프로세스 (D8 run_stage), {runs}번")
    for name, cmd, outs in stages(camera):
        for i in range(runs):
            sec, reason = timed(lambda: run_all.run_stage(D5, cmd, outs))
            rows.append(("before", name, i + 1, round(sec, 2), reason))

    print(f"\n[고친 뒤] 상주 프로세스 (stage_worker.py), {runs}번")
    worker = Worker(CODE)
    try:
        sec, _ = timed(lambda: worker._ask(do="warm"))
        rows.append(("after", "앱 켤 때 미리 읽기(1회)", 1, round(sec, 2), ""))
        for name, cmd, outs in stages(camera):
            for i in range(runs):
                sec, reason = timed(lambda: worker.run(D5, cmd, outs))
                rows.append(("after", name, i + 1, round(sec, 2), reason))
    finally:
        worker.close()

    with open(OUT / "bench_stages.csv", "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["mode", "stage", "run", "seconds", "reason"])
        writer.writerows(rows)
    print("\n단계              방식      평균     최소     최대   (실패)")
    for mode in ("before", "after"):
        for name in dict.fromkeys(r[1] for r in rows if r[0] == mode):
            sel = [r for r in rows if r[0] == mode and r[1] == name]
            secs = [r[3] for r in sel]
            fail = sum(bool(r[4]) for r in sel)
            print(f"{name:16s} {'고치기 전' if mode == 'before' else '고친 뒤':6s} {statistics.mean(secs):7.2f}s {min(secs):7.2f}s {max(secs):7.2f}s  {fail or ''}")
    print("저장:", (OUT / "bench_stages.csv").as_posix(), (OUT / "bench_breakdown.csv").as_posix())


if __name__ == "__main__":
    main()
