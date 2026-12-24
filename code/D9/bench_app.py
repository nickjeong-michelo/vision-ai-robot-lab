"""D9 앱(연습 모드)의 「촬영 → 검출 → 좌표변환」을 고치기 전(D8 run_stage)과 고친 뒤(stage_worker)로 N번씩 잰다.

실행: code/D9에서  python bench_app.py      (횟수 기본 5. python bench_app.py 10처럼 바꾼다)
필요: D5/model.pt, D6 연습 파일(code/D6에서 python 0_make_sample.py). 카메라와 로봇은 쓰지 않는다
- 앱의 「촬영」 버튼이 부르는 App._run_stages를 그대로 부른다. 고치기 전은 같은 앱에서 단계마다 새 프로세스(D8 run_stage)로 돌린다
- 연습 모드의 촬영은 카메라 대신 0_make_sample.py가 장면을 만든다
결과: captures/bench_app.csv (mode, stage, run, seconds), 화면에 단계별 평균
"""

import csv
import importlib.util
import statistics
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
spec = importlib.util.spec_from_file_location("app9", HERE / "9_app.py")
app9 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(app9)

RUNS = int(sys.argv[1]) if len(sys.argv) > 1 else 5
rows = []


def measure(label: str, app) -> None:
    for i in range(RUNS):
        start = time.perf_counter()
        done, stopped = app._run_stages()
        total = time.perf_counter() - start
        if stopped:
            raise SystemExit(f"{label} {i + 1}회: {stopped['name']} 멈춤 — {stopped['reason']}")
        for s in done:
            rows.append((label, s["name"], i + 1, s["seconds"]))
        rows.append((label, "합계", i + 1, round(total, 2)))
        print(label, i + 1, {s["name"]: s["seconds"] for s in done}, f"합계 {total:.1f}s", flush=True)


before = app9.App(HERE.parent, real=False)
before._run = lambda folder, args, outs: before.run_all.run_stage(folder, args, outs)  # 고치기 전: 단계마다 새 프로세스
measure("before", before)

start = time.perf_counter()
after = app9.App(HERE.parent, real=False)
after.worker._ask(do="warm")  # 앱을 켤 때 뒤에서 하는 일. 사용자가 버튼을 누르기 전에 끝난다
rows.append(("after", "앱 켤 때 미리 읽기(1회)", 1, round(time.perf_counter() - start, 2)))
try:
    measure("after", after)
finally:
    after.worker.close()

out = HERE / "captures" / "bench_app.csv"
out.parent.mkdir(exist_ok=True)
with open(out, "w", newline="", encoding="utf-8-sig") as f:
    csv.writer(f).writerows([("mode", "stage", "run", "seconds"), *rows])
print("\n단계          고치기 전 평균   고친 뒤 평균")
for name in ("촬영", "검출", "좌표변환", "합계"):
    b = [r[3] for r in rows if r[0] == "before" and r[1] == name]
    a = [r[3] for r in rows if r[0] == "after" and r[1] == name]
    print(f"{name:8s} {statistics.mean(b):8.2f}s ({min(b):.1f}~{max(b):.1f})  {statistics.mean(a):8.2f}s ({min(a):.1f}~{max(a):.1f})")
print("저장:", out)
