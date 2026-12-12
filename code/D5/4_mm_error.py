"""D5 실습 4 — 사진 위치(u, v, Z)를 mm로 바꾼 값이 줄자로 잰 값과 얼마나 다른지 잰다. 오차 사슬(D2 → D5 → D6 → D7 → D9)의 D5 값이다.

물체 중심을 작업대 위 줄자 눈금 점에 놓고 찍어 target.json을 얻는다. 점마다 줄자 위치(x, y mm)를 같이 적는다.
점 사이 거리는 카메라가 어느 쪽을 보든 같으므로, 사진에서 구한 거리와 줄자 거리를 비교한다(로봇 베이스 좌표가 없어도 된다).
실행: python 4_mm_error.py add 이름 x_mm y_mm   (2_pick_target.py를 실행해 target.json이 만들어진 직후. mm_points.csv에 한 줄 쌓는다)
      python 4_mm_error.py                       (점 3개 이상. 모든 점 쌍의 거리 차이를 계산해 captures/mm_error.json을 만든다)
      python 4_mm_error.py reset                 (mm_points.csv를 지운다)
연습: python 4_mm_error.py sample                (카메라 없이 연습 점 5개로 계산한다. captures/mm_error.json에 practice: true로 저장한다)
필요: intrinsics.json (code/D6 python 1_save_intrinsics.py가 만든다. 연습은 필요 없다)
결과: 화면에 점 쌍마다 사진 거리, 줄자 거리, 차이(mm), captures/mm_error.json, mm_points.csv
"""

import csv
import itertools
import json
import math
import sys
from pathlib import Path

from mm_tools import load_k, to_mm

POINTS_PATH = Path("mm_points.csv")
TARGET_PATH = Path("target.json")
OUT_PATH = Path("captures/mm_error.json")
FIELDS = ["name", "x_mm", "y_mm", "u", "v", "z_mm"]
# 연습 점: 줄자 눈금 5곳(가운데 점과 가로 100 mm 간격 3개, 세로 100 mm 간격 3개), 실제 놓은 자리는 눈금에서 ±1 mm쯤 어긋난다
PRACTICE_POINTS = [
    {"name": "p1", "x_mm": 0.0, "y_mm": 0.0, "u": 423.6, "v": 511.0, "z_mm": 554.0},
    {"name": "p2", "x_mm": 100.0, "y_mm": 0.0, "u": 639.9, "v": 515.1, "z_mm": 551.0},
    {"name": "p3", "x_mm": 200.0, "y_mm": 0.0, "u": 856.4, "v": 512.3, "z_mm": 555.5},
    {"name": "p4", "x_mm": 100.0, "y_mm": 100.0, "u": 635.4, "v": 725.8, "z_mm": 556.1},
    {"name": "p5", "x_mm": 100.0, "y_mm": -100.0, "u": 639.5, "v": 290.0, "z_mm": 548.5},
]


def read_points() -> list[dict]:
    if not POINTS_PATH.exists():
        return []
    with POINTS_PATH.open(encoding="utf-8") as f:
        return [{"name": r["name"], **{key: float(r[key]) for key in FIELDS[1:]}} for r in csv.DictReader(f)]


def add_point(name: str, x_mm: float, y_mm: float) -> None:
    """target.json의 (u, v, Z)와 줄자 위치를 mm_points.csv에 쌓는다. 같은 이름이 있으면 바꾼다."""
    if not TARGET_PATH.exists():
        raise SystemExit("target.json이 없습니다. 목표 물체를 점 위에 놓고 1_capture_scene.py → 2_pick_target.py를 먼저 실행하세요.")
    t = json.loads(TARGET_PATH.read_text(encoding="utf-8"))
    points = [p for p in read_points() if p["name"] != name]
    points.append({"name": name, "x_mm": x_mm, "y_mm": y_mm, "u": t["u"], "v": t["v"], "z_mm": t["z_mm"]})
    with POINTS_PATH.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(points)
    print(f"{name}: 줄자 ({x_mm:g}, {y_mm:g}) mm  사진 u {t['u']}  v {t['v']}  Z {t['z_mm']} mm  → {POINTS_PATH.as_posix()} ({len(points)}점)")


def pair_rows(points: list[dict], k: dict) -> list[dict]:
    """모든 점 쌍에서 (사진으로 구한 거리, 줄자 거리, 차이)를 구한다."""
    rows = []
    for a, b in itertools.combinations(points, 2):
        xa, ya = to_mm(a["u"], a["v"], a["z_mm"], k)
        xb, yb = to_mm(b["u"], b["v"], b["z_mm"], k)
        # TODO(빈칸 1): 사진에서 구한 두 점 사이 거리(mm)를 쓴다. t09와 같은 줄이다.
        measured = ____
        reference = math.hypot(a["x_mm"] - b["x_mm"], a["y_mm"] - b["y_mm"])  # 줄자로 잰 거리
        # TODO(빈칸 2): 오차(mm)를 쓴다. 사진에서 구한 거리에서 줄자 거리를 뺀다.
        error = ____
        rows.append({"name": f"{a['name']}-{b['name']}", "measured_mm": round(measured, 2), "reference_mm": round(reference, 2), "error_mm": round(error, 2)})
    return rows


def main() -> None:
    args = sys.argv[1:]
    if args and args[0] == "add":
        if len(args) != 4:
            raise SystemExit("사용법: python 4_mm_error.py add 이름 x_mm y_mm   예: python 4_mm_error.py add p1 0 0")
        add_point(args[1], float(args[2]), float(args[3]))
        return
    if args and args[0] == "reset":
        POINTS_PATH.unlink(missing_ok=True)
        print(f"{POINTS_PATH.as_posix()}를 지웠습니다.")
        return
    practice = bool(args) and args[0] == "sample"
    points = PRACTICE_POINTS if practice else read_points()
    if len(points) < 3:
        raise SystemExit(f"점이 {len(points)}개입니다. 3개 이상 필요합니다(5개 권장). python 4_mm_error.py add 이름 x_mm y_mm로 쌓으세요.")

    rows = pair_rows(points, load_k(practice))
    print("점 쌍   사진 거리(mm)  줄자 거리(mm)  차이(mm)")
    for r in rows:
        print(f"{r['name']:6s} {r['measured_mm']:12.2f} {r['reference_mm']:13.2f} {r['error_mm']:+9.2f}")
    errors = [abs(r["error_mm"]) for r in rows]
    result = {
        "day": "D5",
        "what": "물체 중심 (u, v, Z)를 mm로 바꾼 점 사이 거리와 줄자로 잰 점 사이 거리의 차이",
        "unit": "mm",
        "practice": practice,
        "n": len(rows),
        "mean_abs_mm": round(sum(errors) / len(errors), 2),
        "max_abs_mm": round(max(errors), 2),
        "rows": rows,
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"점 {len(points)}개, 쌍 {len(rows)}개: 평균 |차이| {result['mean_abs_mm']} mm, 최대 {result['max_abs_mm']} mm{'  (연습 값)' if practice else ''}")
    print("저장:", OUT_PATH.as_posix())


if __name__ == "__main__":
    main()
