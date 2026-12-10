"""D5 제출 확인 — 오늘 낼 파일이 있는지 보고, 파일에서 읽은 값을 요약한다.

실행: python submit.py   (code/D5 폴더에서)
- 손으로 적거나 재서 넣을 값은 없다. 모든 값은 스크립트가 저장한 파일에서 읽는다. 연습 장면(captures/sample 폴더)과 그 결과는 세지 않는다.
- 실습마다 항목이 「통과」인지 본다. 마지막 줄이 「모두 통과」면 강사에게 보여 준다.
- 파일이 있고 값이 가능한 범위인지만 본다. 결과가 맞는지는 강사 확인에서 말로 답한다.
"""

import csv
import json
import re
from pathlib import Path
from statistics import median

import cv2
import numpy as np

SCORE_MINS = ["0.3", "0.5", "0.7", "0.9"]
TRIALS = 10  # 실습 4의 시험 횟수. runs.csv의 앞 10줄이 실습 4다
missing = []


def check(label, ok, detail="", fail="없음"):
    """항목 하나를 출력하고, 통과가 아니면 남은 항목에 넣는다."""
    print(f"  {'통과' if ok else fail}  {label}{'  ' + detail if detail else ''}")
    if not ok:
        missing.append(label)


def read_csv(path):
    if not path.exists():
        return []
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def number(value, low, high):
    """값이 low~high 사이의 숫자인가."""
    try:
        return low <= float(value) <= high
    except (TypeError, ValueError):
        return False


def read_source(name, pattern):
    path = Path(name)
    found = re.search(pattern, path.read_text(encoding="utf-8"), re.M) if path.exists() else None
    return found[1] if found else None


def lab1():
    print("실습 1")
    depth = cv2.imread("captures/scene_depth.tiff", cv2.IMREAD_UNCHANGED) if Path("captures/scene_depth.tiff").exists() else None
    for name in ("floor_depth.tiff", "scene_color.png", "scene_depth.tiff"):
        check(f"captures/{name}", Path("captures", name).exists())
    check("model.pt", Path("model.pt").exists())
    if depth is not None:
        empty = float(np.mean(~np.isfinite(depth) | (depth <= 0)))
        print(f"      장면 depth의 빈 픽셀 {empty:.1%} (captures/missing.png에서 위치를 본다)")


def lab2():
    print("실습 2")
    rows = read_csv(Path("objects.csv"))
    ok = bool(rows) and all(number(r["class"], 0, 99) and number(r["z_mm"], 1, 5000) and number(r["angle_deg"], -90, 90) for r in rows)
    check("objects.csv (물체 표)", ok, f"물체 {len(rows)}개" if rows else "", "범위 밖" if rows else "없음")
    diffs = read_csv(Path("depth_check.csv"))
    check("depth_check.csv (depth 방식과 비교)", bool(diffs))
    matched = [r for r in diffs if r["dz_mm"]]
    if matched:
        worst = max(matched, key=lambda r: abs(float(r["dz_mm"])))
        print(f"      ΔZ가 가장 큰 물체: #{worst['no']} 클래스 {worst['class']}  ΔZ {worst['dz_mm']} mm  (이유는 강사 확인에서 말한다)")
    if len(matched) < len(diffs):
        print(f"      매칭 없음 {len(diffs) - len(matched)}개")


def lab3():
    print("실습 3")
    target = read_json(Path("target.json"))
    keys = ("u", "v", "z_mm", "angle_deg")
    check("target.json", bool(target) and number(target.get("z_mm"), 1, 5000) and number(target.get("angle_deg"), -90, 90), "", "범위 밖" if target else "없음")
    check("captures/target.png", Path("captures/target.png").exists())
    before, after = read_json(Path("target_before.json")), read_json(Path("target_rot90.json"))
    check("target_before.json (돌리기 전)", bool(before))
    check("target_rot90.json (약 90° 돌린 뒤)", bool(after))
    if before and after and all(k in before and k in after for k in keys):
        change = {k: after[k] - before[k] for k in keys}
        print(f"      바뀐 양  u {change['u']:+.1f} px  v {change['v']:+.1f} px  angle_deg {change['angle_deg']:+.1f}°")


def lab4():
    print("실습 4")
    rows = read_csv(Path("runs.csv"))[:TRIALS]
    check(f"runs.csv ({TRIALS}회)", len(rows) >= TRIALS, f"{len(rows)}회", "없음" if not rows else "범위 밖")
    found = [r for r in rows if r["target_found"] == "1"]
    if rows:
        print(f"      목표 물체를 찾은 회 {len(found)} / {len(rows)}  (성공과 실패 유형은 target.png를 보고 강사 확인에서 말한다)")
    if len(found) >= 2:
        z = [float(r["z_mm"]) for r in found]
        mid = median(z)
        far = max(range(len(found)), key=lambda i: abs(z[i] - mid))
        print(f"      Z 중앙값 {mid:.1f} mm, 가장 먼 회 {rows.index(found[far]) + 1}번 (Z {z[far]:.1f} mm, 차이 {abs(z[far] - mid):.1f} mm)")


def lab5():
    print("실습 5")
    later = read_csv(Path("runs.csv"))[TRIALS:]
    counts = {}
    for r in later:
        counts[f"{float(r['score_min']):g}"] = r["found"]  # 같은 SCORE_MIN을 여러 번 실행하면 마지막 값
    for t in SCORE_MINS:
        check(f"runs.csv에 SCORE_MIN {t} 실행 줄", t in counts, f"찾은 물체 {counts[t]}개" if t in counts else "")
    target = read_source("2_pick_target.py", r"^TARGET = (\d+)")
    score_min = read_source("detector.py", r"^SCORE_MIN = ([\d.]+)")
    check("조 설정 TARGET (2_pick_target.py)", target is not None, f"TARGET = {target}" if target else "")
    check("조 설정 SCORE_MIN (detector.py)", score_min is not None and number(score_min, 0.01, 0.99), f"SCORE_MIN = {score_min}" if score_min else "", "범위 밖")
    if later:
        print(f"      조 설정으로 다시 실행한 마지막 줄: 찾은 물체 {later[-1]['found']}개, 목표 물체 {'찾음' if later[-1]['target_found'] == '1' else '못 찾음'}")


if __name__ == "__main__":
    for lab in (lab1, lab2, lab3, lab4, lab5):
        lab()
    print("모두 통과" if not missing else f"남은 항목 {len(missing)}개")
