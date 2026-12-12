"""D2 5_mm_error — 높이 맵으로 잰 물체 높이와 자로 잰 높이의 mm 오차를 표로 만들어 mm_error.json에 저장한다.

실행: python 5_mm_error.py   (3_find_objects.py와 my_values.py의 RULER_HEIGHTS_MM을 먼저 채운다)
연습: python 5_mm_error.py sample   (카메라 없이. captures/sample/objects.json과 0_make_sample.py가 만든 영상의 정해진 높이를 쓰고, 결과는 captures/sample/mm_error.json에 쓴다)
결과: captures/mm_error.json = {"day", "what", "unit", "practice", "n", "mean_abs_mm", "max_abs_mm", "rows": [{"name", "measured_mm", "reference_mm", "error_mm"}]}
- 행: 물체 표(objects.json)의 물체마다 한 행, 가운데·가장자리에 놓은 물체(objects_center.json, objects_edge.json)가 있으면 각각 한 행,
  7_scene_runs.py가 자로 잰 높이(--ref)와 함께 남긴 장면(scene_runs.csv)마다 한 행.
- D5 이후의 mm 오차 연결(D5 위치, D6 로봇 끝, D7 도착, D9 최종)이 이 형식으로 이어진다. 연습 파일은 practice가 true다.
- 빈칸 두 줄은 t13_error_stats.py에서 채운 줄과 같다.
"""

import csv
import importlib
import json
import sys
from pathlib import Path

import numpy as np

import my_values

PRACTICE = "sample" in sys.argv[1:]  # 카메라 없이 연습: 실제로 찍은 captures 파일은 건드리지 않는다
CAP = Path("captures/sample") if PRACTICE else Path("captures")


def read_json(name: str) -> dict:
    path = CAP / name
    return json.loads(path.read_text()) if path.exists() else {}


def collect_rows() -> list[tuple[str, float, float]]:
    """(이름, 높이 맵으로 잰 높이, 기준 높이) 목록. 기준 높이는 자로 잰 값, 연습이면 0_make_sample.py의 정해진 높이."""
    objects = read_json("objects.json").get("objects", [])
    if not objects:
        raise SystemExit(f"{CAP.as_posix()}/objects.json이 없거나 물체가 0개입니다. python 3_find_objects.py{' sample' if PRACTICE else ''}를 먼저 실행하세요.")
    if PRACTICE:
        refs = [o[3] for o in importlib.import_module("0_make_sample").OBJECTS]
    else:
        refs = list(my_values.RULER_HEIGHTS_MM)
    if len(refs) != len(objects) or not all(isinstance(r, (int, float)) for r in refs):
        raise SystemExit(f"물체 표는 {len(objects)}개인데 기준 높이는 {refs}입니다. my_values.py의 RULER_HEIGHTS_MM에 물체 표 순서대로 자로 잰 높이를 모두 숫자로 넣으세요.")
    rows = [(f"#{i}", o["height_mm"], ref) for i, (o, ref) in enumerate(zip(objects, refs))]
    if PRACTICE:
        return rows
    one = refs[my_values.CENTER_EDGE_OBJECT]
    for name in ("center", "edge"):
        found = read_json(f"objects_{name}.json").get("objects", [])
        if len(found) == 1:
            rows.append((name, found[0]["height_mm"], one))
    runs = CAP / "scene_runs.csv"
    if runs.exists():
        with runs.open(newline="") as f:
            for r in csv.DictReader(f):
                if r["ref_mm"]:
                    rows.append((r["task"], max(float(h) for h in r["heights_mm"].split(" ")), float(r["ref_mm"])))
    return rows


def main() -> None:
    rows, errors = [], []
    for name, measured, ref in collect_rows():
        # TODO(빈칸 1): 오차 = 높이 맵으로 잰 값 − 자로 잰 값 (mm). 부호를 남긴다. t13과 같다.
        error = ____
        errors.append(error)
        rows.append({"name": name, "measured_mm": round(measured, 2), "reference_mm": round(float(ref), 2), "error_mm": round(error, 2)})
    # TODO(빈칸 2): 평균 절대 오차(mm) = 오차 절댓값의 평균. t13과 같다.
    mean_abs = ____
    max_abs = float(np.max(np.abs(errors)))

    print("이름     높이 맵   자     오차 (mm)")
    for r in rows:
        print(f"{r['name']:<8} {r['measured_mm']:7.1f} {r['reference_mm']:6.1f} {r['error_mm']:+7.1f}")
    worst = max(rows, key=lambda r: abs(r["error_mm"]))
    print(f"평균 절대 오차 {mean_abs:.2f} mm, 최대 {max_abs:.2f} mm ({worst['name']}), 평균 오차(부호 있음) {float(np.mean(errors)):+.2f} mm")
    noise = read_json("height_summary.json").get("floor_noise_p99_mm")
    if isinstance(noise, (int, float)):
        print(f"바닥 노이즈 99% {noise:.2f} mm와 견주면: 최대 오차가 {max_abs / noise:.1f}배")
    out = {"day": "D2", "what": "높이 맵으로 잰 물체 높이와 자로 잰 높이의 차이", "unit": "mm", "practice": PRACTICE,
           "n": len(rows), "mean_abs_mm": round(mean_abs, 3), "max_abs_mm": round(max_abs, 3), "rows": rows}
    (CAP / "mm_error.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"저장: {CAP.as_posix()}/mm_error.json")


if __name__ == "__main__":
    main()
