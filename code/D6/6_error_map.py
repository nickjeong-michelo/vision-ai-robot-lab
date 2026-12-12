"""D6 실습 4 — 5회 오차를 물체 자리별 표로 만들고, 카메라 바로 아래에서 멀수록 오차가 커지는지 본다.

실행: python 6_error_map.py          my_values.py의 ERROR_DX_MM, ERROR_DY_MM, HEIGHT_RULER_MM, captures/move_log.csv 실습실 이동 5회, T_base_cam.json을 읽는다
      python 6_error_map.py sample   연습 값으로 돈다 (실습 4의 이동 전에 표 모양을 본다)
카메라 바로 아래 = T_base_cam의 이동 성분 X, Y. 이 점에서 멀수록 오차가 커지면 방향 R이나 내부 파라미터, 자리와 상관없이 같으면 이동 성분 t를 의심한다.
결과: captures/error_map.csv
my_values.py에 같은 자리 반복, 높이 50 mm, 보정 이동 값을 넣었으면 그 요약도 이어서 출력한다.
"""

import csv
import json
import math
import sys
from pathlib import Path

import numpy as np

import my_values

OUT_PATH = Path("captures") / "error_map.csv"
MOVE_LOG = Path("captures") / "move_log.csv"
MAX_ERROR_MM = 200.0  # 이보다 크면 잘못 옮겨 적은 값으로 보고 요약에서 뺀다
SLOPE_NOTE_MM = 1.0  # 카메라에서 100 mm 멀어질 때 거리가 이만큼 이상 커지면 「자리에 따라 다르다」고 본다. 참고값이다(강사가 정한 기준이 아니다)
# 연습 값: D5 연습 장면 0~4번의 베이스 X, Y, 가상의 ΔX, ΔY, 줄자로 잰 끝단 높이(mm). 5_make_offset.py의 연습 값과 같다. 자로 잰 값이 아니다
SAMPLE_XY = [(535.5, 98.0), (382.1, 195.4), (365.2, -3.7), (602.5, -127.8), (579.5, 99.9)]
SAMPLE_DX = [5.0, 3.2, 3.0, 5.8, 5.6]
SAMPLE_DY = [1.2, 2.3, 0.0, -1.5, 1.2]
SAMPLE_HEIGHT = [101.0, 99.5, 100.5, 99.0, 100.0]
SAMPLE_CAMERA_XY = (450.0, 0.0)
SAMPLE_WORKSPACE = {"x": [250.0, 750.0], "y": [-350.0, 350.0]}


def trial_moves() -> list[dict]:
    """move_log.csv의 실습실 5회 측정 이동(kind가 trial이거나 비어 있는 줄)."""
    if not MOVE_LOG.exists():
        return []
    with MOVE_LOG.open(encoding="utf-8", newline="") as f:
        return [r for r in csv.DictReader(f) if r["mode"] == "real" and (r.get("kind") or "trial") == "trial"]


def margin_mm(row: dict, workspace: dict) -> float:
    """목표 X, Y에서 작업 범위 네 가장자리까지 남은 거리 중 가장 작은 값."""
    x, y = float(row["x_mm"]), float(row["y_mm"])
    (x0, x1), (y0, y1) = workspace["x"], workspace["y"]
    return min(x - x0, x1 - x, y - y0, y1 - y)


def read_inputs(sample: bool) -> dict:
    """회마다 목표 X, Y, ΔX, ΔY, 높이 오차와 카메라 X, Y, 작업 범위."""
    if sample:
        return {"xy": SAMPLE_XY, "dx": SAMPLE_DX, "dy": SAMPLE_DY, "dz": [h - 100.0 for h in SAMPLE_HEIGHT], "cam": SAMPLE_CAMERA_XY, "workspace": SAMPLE_WORKSPACE}
    moves = trial_moves()[-5:]
    values = my_values.ERROR_DX_MM + my_values.ERROR_DY_MM + my_values.HEIGHT_RULER_MM
    if len(moves) < 5 or any(v is None for v in values):
        raise SystemExit(f"실습 4의 5회 이동(move_log.csv, 지금 {len(moves)}회)과 my_values.py의 ERROR_DX_MM, ERROR_DY_MM, HEIGHT_RULER_MM 5개씩이 먼저 필요합니다. 연습은 python 6_error_map.py sample")
    t = json.loads(Path("T_base_cam.json").read_text(encoding="utf-8"))["T_base_cam"]
    robot = json.loads(Path("robot.json").read_text(encoding="utf-8"))
    return {
        "xy": [(float(m["x_mm"]), float(m["y_mm"])) for m in moves],
        "dx": my_values.ERROR_DX_MM,
        "dy": my_values.ERROR_DY_MM,
        "dz": [h - float(m["clearance_mm"]) for h, m in zip(my_values.HEIGHT_RULER_MM, moves)],
        "cam": (t[0][3], t[1][3]),
        "workspace": robot["workspace_mm"],
    }


def radial_mm(xy: list[tuple[float, float]], cam: tuple[float, float]) -> np.ndarray:
    return np.array([math.hypot(x - cam[0], y - cam[1]) for x, y in xy])


def slope_per_100mm(r: np.ndarray, dist: np.ndarray) -> float:
    """카메라에서 100 mm 멀어질 때 거리가 얼마나 커지는지(mm)."""
    # TODO(빈칸): r(가로)와 dist(세로)에 직선을 맞춰 기울기를 구한다. np.polyfit(r, dist, 1)[0]에 100을 곱한다.
    return ____


def write_csv(rows: list[list]) -> None:
    OUT_PATH.parent.mkdir(exist_ok=True)
    with OUT_PATH.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["trial", "x_mm", "y_mm", "radial_mm", "edge_margin_mm", "dx_mm", "dy_mm", "dist_mm", "dz_mm"])
        w.writerows(rows)


def filled(*lists: list) -> bool:
    """자로 잰 값이 모두 숫자로 채워졌는지(비어 있거나 터무니없이 크면 False)."""
    return all(isinstance(v, (int, float)) and abs(v) <= MAX_ERROR_MM for values in lists for v in values)


def show_summary(dist: np.ndarray, sample: bool) -> None:
    """실습실 값일 때만: 5회 평균·최대와 통과 기준, 같은 자리 반복·높이 50 mm·보정 이동 요약."""
    if sample:
        return
    print(f"ΔX 평균 {np.mean(my_values.ERROR_DX_MM):+.1f} mm  ΔY 평균 {np.mean(my_values.ERROR_DY_MM):+.1f} mm  평균 거리 {np.mean(dist):.1f} mm  최대 거리 {np.max(dist):.1f} mm")
    limit = my_values.PASS_LIMIT_MM
    if isinstance(limit, (int, float)) and limit > 0:
        over = int(np.sum(dist > limit))
        print(f"통과 기준 {limit} mm: 5회 중 넘은 회 {over}회" + (" → 모두 이내" if over == 0 else ""))
    if filled(my_values.REPEAT_DX_MM, my_values.REPEAT_DY_MM):
        print(f"같은 자리 3회 흔들림: ΔX 범위 {max(my_values.REPEAT_DX_MM) - min(my_values.REPEAT_DX_MM):.1f} mm  ΔY 범위 {max(my_values.REPEAT_DY_MM) - min(my_values.REPEAT_DY_MM):.1f} mm (큰 값 − 작은 값)")
    if filled(my_values.LOW_DX_MM, my_values.LOW_DY_MM):
        low = sum(math.hypot(a, b) for a, b in zip(my_values.LOW_DX_MM, my_values.LOW_DY_MM)) / 2
        print(f"5회째 자리: 높이 100 mm에서 거리 {dist[4]:.1f} mm → 50 mm에서 평균 {low:.1f} mm")
    if filled(my_values.OFFSET_DX_MM, my_values.OFFSET_DY_MM):
        after = [math.hypot(a, b) for a, b in zip(my_values.OFFSET_DX_MM, my_values.OFFSET_DY_MM)]
        print("회 1~3 거리 보정 전 → 후: " + "  ".join(f"{b:.1f} → {a:.1f}" for b, a in zip(dist[:3], after)) + f"  (평균 {np.mean(dist[:3]):.1f} → {np.mean(after):.1f} mm)")


def main() -> None:
    if sys.argv[1:] not in ([], ["sample"]):
        raise SystemExit("인자는 없거나 sample 하나다. python 6_error_map.py 또는 python 6_error_map.py sample")
    if not Path("6_error_map.py").exists():
        raise SystemExit("터미널이 code/D6 폴더가 아닙니다. cd code/D6로 옮긴 뒤 다시 실행하세요.")
    data = read_inputs(sys.argv[1:] == ["sample"])
    r = radial_mm(data["xy"], data["cam"])
    dist = np.array([math.hypot(a, b) for a, b in zip(data["dx"], data["dy"])])
    rows = []
    print("회  목표 X  목표 Y  카메라 아래에서  가장자리까지     ΔX     ΔY   거리     ΔZ")
    for i, ((x, y), dx, dy, dz) in enumerate(zip(data["xy"], data["dx"], data["dy"], data["dz"])):
        edge = margin_mm({"x_mm": x, "y_mm": y}, data["workspace"])
        rows.append([i + 1, x, y, round(r[i], 1), round(edge, 1), dx, dy, round(dist[i], 1), round(dz, 1)])
        print(f"{i + 1}  {x:7.1f} {y:7.1f} {r[i]:14.1f} {edge:12.1f} {dx:6.1f} {dy:6.1f} {dist[i]:6.1f} {dz:6.1f}")
    write_csv(rows)
    slope = slope_per_100mm(r, dist)
    print(f"카메라에서 100 mm 멀어질 때 거리 {slope:+.1f} mm  (상관계수 r = {np.corrcoef(r, dist)[0, 1]:+.2f})")
    far = "자리에 따라 다르다 → 방향 R, 내부 파라미터를 의심" if abs(slope) >= SLOPE_NOTE_MM else "자리와 상관이 작다 → 이동 성분 t를 의심"
    print(f"읽는 법: {far} (기준 {SLOPE_NOTE_MM:g} mm / 100 mm는 참고값). ΔZ 평균 {np.mean(data['dz']):+.1f} mm: 0에서 멀면 z_mm나 CLEARANCE_MM, 끝단 길이 설정을 본다")
    show_summary(dist, sys.argv[1:] == ["sample"])
    print("저장:", OUT_PATH.as_posix())


if __name__ == "__main__":
    main()
