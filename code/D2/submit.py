"""D2 제출 확인 — 오늘 낼 파일이 있는지 보고, 자로 잰 값을 넣는다.

실행: python submit.py   (code/D2 폴더에서. 카메라는 쓰지 않고 captures 폴더의 파일만 읽는다. 연습 영상(captures/sample 폴더)은 세지 않는다)
"""

import csv
import json
from pathlib import Path

# 사람이 재거나 칠판에서 옮기는 값. 실습이 끝나면 숫자로 바꾼다.
PLACED_COUNT = None  # 개. 강사가 칠판에 적은, 작업대에 놓은 물체 수
TAPE_CENTER_MM = None  # mm. 줄자로 잰 카메라 앞면에서 작업대 가운데까지 거리 (실습 1)
RULER_HEIGHTS_MM = [None, None, None]  # mm. 자로 잰 물체 높이. 물체 표(3_find_objects.py) 순서, 위에서 아래 (실습 2, 4)

CAP = Path("captures")
MISSING: list[str] = []


def show(label: str, value, lo: float, hi: float, unit: str = "") -> None:
    """숫자가 있고 lo~hi 안이면 통과, 없으면 없음, 밖이면 범위 밖."""
    if not isinstance(value, (int, float)):
        status = "없음"
    elif not lo <= value <= hi:
        status = "범위 밖"
    else:
        status = "통과"
    if status != "통과":
        MISSING.append(label)
    shown = f"{round(value, 0 if unit == '개' else 1) + 0.0:{'.0f' if unit == '개' else '.1f'}}{unit}" if isinstance(value, (int, float)) else "-"
    print(f"  {status:<4} {label}: {shown}")


def need_files(*names: str) -> None:
    for name in names:
        found = (CAP / name).exists()
        if not found:
            MISSING.append(name)
        print(f"  {'통과' if found else '없음':<4} captures/{name}")


def read_json(name: str) -> dict:
    path = CAP / name
    return json.loads(path.read_text()) if path.exists() else {}


def read_csv(name: str) -> list[dict]:
    path = CAP / name
    if not path.exists():
        return []
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def lab1() -> None:
    print("실습 1. 빈 작업대와 물체 장면 찍기")
    need_files("camera_setting.json", "floor_depth.tiff", "scene_color.png", "scene_depth.tiff", "floor_points.json")
    setting = read_json("camera_setting.json")
    if setting:
        print(f"  D1에서 고른 폴더 {setting.get('source')}: 3D 노출 {setting.get('exposure_ms')} ms, 표면 평활화 {setting.get('surface_smoothing')}, D1 노이즈 σ {setting.get('sigma_mm')} mm")
    points = read_json("floor_points.json")
    for key in ("left_top", "right_top", "center", "left_bottom", "right_bottom"):
        show(f"바닥 depth {key}", points.get(f"{key}_mm"), 100, 5000, " mm")
    show("줄자로 잰 가운데 거리 TAPE_CENTER_MM", TAPE_CENTER_MM, 100, 5000, " mm")
    center = points.get("center_mm")
    depths = [v for v in points.values() if isinstance(v, (int, float))]
    if depths and isinstance(center, (int, float)) and isinstance(TAPE_CENTER_MM, (int, float)):
        print(f"  가운데 depth − 줄자: {center - TAPE_CENTER_MM:+.1f} mm, 다섯 곳의 최대 − 최소: {max(depths) - min(depths):.1f} mm")


def lab2() -> None:
    print("실습 2. 높이 맵 만들기")
    need_files("height_vis.png", "height_summary.json", "clicks.csv")
    for key, mm in read_json("height_summary.json").get("floor_height_mm", {}).items():
        show(f"바닥 높이 {key}", mm, -50, 50, " mm")
    clicks = [float(r["height_mm"]) for r in read_csv("clicks.csv") if float(r["height_mm"]) >= 5]
    for i, ruler in enumerate(RULER_HEIGHTS_MM):
        show(f"자로 잰 높이 #{i} RULER_HEIGHTS_MM", ruler, 1, 500, " mm")
    picked = clicks[-len(RULER_HEIGHTS_MM):]  # 다시 클릭했으면 마지막 클릭을 쓴다
    if len(picked) < len(RULER_HEIGHTS_MM):
        MISSING.append("물체 윗면 클릭")
        print(f"  없음 물체 윗면 클릭: {len(picked)}개 (필요 {len(RULER_HEIGHTS_MM)}개)")
    for i, (click, ruler) in enumerate(zip(picked, RULER_HEIGHTS_MM)):
        diff = f"{click - ruler:+.1f}" if isinstance(ruler, (int, float)) else "-"
        print(f"  #{i} 높이 맵 {click:.1f} mm, 자 {ruler} mm, 오차 {diff} mm")


def lab3() -> None:
    print("실습 3. 물체 개수 맞추기")
    need_files("mask.png", "objects.png", "objects.json", "threshold_log.csv")
    show("놓은 물체 수 PLACED_COUNT", PLACED_COUNT, 1, 50, "개")
    log = read_csv("threshold_log.csv")
    if not log:
        return
    last = log[-1]
    print(f"  마지막 실행: H_MIN={last['h_min_mm']} mm, MIN_AREA={last['min_area_px']} px, 찾은 개수 {last['count']}개 (우리 조 값)")
    good = [r for r in log if isinstance(PLACED_COUNT, int) and int(r["count"]) == PLACED_COUNT]
    for col, name in (("h_min_mm", "H_MIN"), ("min_area_px", "MIN_AREA")):
        tried = sorted({float(r[col]) for r in log})
        found = sorted({float(r[col]) for r in good})
        ok = len(tried) >= 2
        if not ok:
            MISSING.append(f"{name} 바꿔 보기")
        print(f"  {'통과' if ok else '없음':<4} {name} 값을 바꿔 본 것 {len(tried)}가지, 개수가 맞은 값 {found[:1] + found[-1:] if found else '-'}")


def lab4() -> None:
    print("실습 4. 물체 표와 실제 비교")
    need_files("objects.json", "objects_center.json", "objects_edge.json")
    objects = read_json("objects.json").get("objects", [])
    for i, o in enumerate(objects):
        ruler = RULER_HEIGHTS_MM[i] if i < len(RULER_HEIGHTS_MM) else None
        diff = f"{o['height_mm'] - ruler:+.1f}" if isinstance(ruler, (int, float)) else "-"
        print(f"  #{i} 표 {o['height_mm']:.1f} mm, 자 {ruler} mm, 차이 {diff} mm, 각도 {o['angle_deg']:.1f}°")
    for name in ("center", "edge"):
        found = read_json(f"objects_{name}.json").get("objects", [])
        if len(found) == 1:
            o = found[0]
            print(f"  {name}: 높이 {o['height_mm']:.1f} mm, 각도 {o['angle_deg']:.1f}°, 면적 {o['area_px']:.0f} px")
        elif (CAP / f"objects_{name}.json").exists():
            MISSING.append(f"{name} 물체 1개")
            print(f"  범위 밖 {name}: 물체가 {len(found)}개 (1개여야 한다)")


def lab5() -> None:
    print("실습 5. 확인 실험")
    rows = {r["experiment"]: r for r in read_csv("live_log.csv")}  # 같은 실험을 다시 했으면 마지막 줄
    for letter in "abcdefgh":
        exists = (CAP / f"live_{letter}.png").exists() and letter in rows
        if not exists:
            MISSING.append(f"실험 {letter}")
        r = rows.get(letter)
        print(f"  {'통과' if exists else '없음':<4} 실험 {letter}: " + (f"{r['count']}개, H_MIN={r['h_min_mm']} mm, 각도 {r['angles_deg']}" if r else "live_log.csv에 없다"))
    fails = list(CAP.glob("live_[0-9][0-9][0-9].png"))
    if not fails:
        MISSING.append("잘못 찾은 화면")
    print(f"  {'통과' if fails else '없음':<4} 잘못 찾은 화면 live_000.png ~ ({len(fails)}장, 활동 A1)")


def main() -> None:
    if not CAP.is_dir():
        raise SystemExit("captures 폴더가 없습니다. code/D2 폴더에서 실행했는지 확인하세요.")
    for lab in (lab1, lab2, lab3, lab4, lab5):
        lab()
    print("모두 통과" if not MISSING else f"남은 항목 {len(MISSING)}개")


if __name__ == "__main__":
    main()
