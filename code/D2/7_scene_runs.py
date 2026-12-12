"""D2 7_scene_runs — 지금 captures에 있는 장면(1_capture_pair.py로 찍은 것)에서 물체를 찾아, 장면 과제 한 줄을 scene_runs.csv에 남긴다.

실행: python 7_scene_runs.py gap2 2   (과제 이름, 찍기 전에 조원에게 말한 예상 개수. 자로 잰 높이가 있으면 --ref 55를 덧붙인다)
연습: 명령 끝에 sample을 붙이면 captures/sample의 연습 영상으로 같은 일을 한다
과제 이름: gap0 gap2 gap5 gap10 stack shadow stand sheet light many (아래 TASKS)
결과: 터미널에 찾은 물체 표와 예상과의 비교, captures/scene_<과제>.png, captures/scene_runs.csv(과제마다 한 줄, 다시 하면 그 줄을 바꾼다)
- 물체는 3_find_objects.py의 find_objects로 찾는다. H_MIN, MIN_AREA는 그 파일의 우리 조 값이다.
- --ref는 자로 잰 가장 높은 곳의 높이(mm)다. 이 값이 있는 줄은 5_mm_error.py가 오차 표에 넣는다.
"""

import csv
import importlib
import sys
from pathlib import Path

import cv2
import numpy as np

fo = importlib.import_module("3_find_objects")  # 파일 이름이 숫자로 시작해 import 문으로는 읽지 못한다
TASKS = {
    "gap0": "물체 두 개를 간격 0 mm로 맞닿게 놓는다 (바닥은 그대로)",
    "gap2": "두 물체 사이에 2 mm 틈을 둔다 (종이나 자 눈금으로 잰다)",
    "gap5": "두 물체 사이에 5 mm 틈을 둔다",
    "gap10": "두 물체 사이에 10 mm 틈을 둔다",
    "stack": "물체 하나 위에 다른 물체를 올린다 (--ref: 쌓은 전체 높이를 자로 잰 값)",
    "shadow": "높은 물체 바로 옆(5 mm 안)에 낮은 물체를 놓는다",
    "stand": "물체 하나를 세워 놓는다 (--ref: 세운 높이를 자로 잰 값)",
    "sheet": "바닥을 찍은 뒤 작업대에 얇고 평평한 판을 깔고 물체를 올려 장면만 다시 찍는다",
    "light": "작업대를 손전등이나 스마트폰 조명으로 옆에서 비추며 장면만 다시 찍는다",
    "many": "물체를 PLACED_COUNT보다 2개 더 놓는다. 서로 떨어뜨려 작업대에 빽빽하게",
}
FIELDS = ["task", "expected", "count", "match", "h_min_mm", "min_area_px", "heights_mm", "areas_px", "valid_pct", "ref_mm"]


def main() -> None:
    args = [a for a in sys.argv[1:] if a != "sample"]
    practice = len(args) < len(sys.argv) - 1
    ref = None
    if "--ref" in args:
        i = args.index("--ref")
        ref = float(args[i + 1]) if i + 1 < len(args) else None
        args = args[:i] + args[i + 2:]
    if len(args) != 2 or args[0] not in TASKS or not args[1].isdigit() or ("--ref" in sys.argv and ref is None):
        raise SystemExit("python 7_scene_runs.py <과제 이름> <예상 개수> [--ref 높이mm]\n" + "\n".join(f"  {k}: {v}" for k, v in TASKS.items()))
    task, expected = args[0], int(args[1])
    cap = Path("captures/sample") if practice else Path("captures")
    paths = [cap / "floor_depth.tiff", cap / "scene_depth.tiff", cap / "scene_color.png"]
    missing = [p for p in paths if not p.exists()]
    if missing:
        raise SystemExit(f"{', '.join(p.as_posix() for p in missing)}가 없습니다. 1_capture_pair.py로 찍거나(연습은 python 0_make_sample.py) 터미널이 code/D2 폴더인지 확인하세요.")
    floor, depth, color = (cv2.imread(str(p), cv2.IMREAD_UNCHANGED if p.suffix == ".tiff" else cv2.IMREAD_COLOR) for p in paths)
    objects, _ = fo.find_objects(floor, depth)
    valid = np.isfinite(depth) & (depth > 0) & (floor > 0)
    print(f"[{task}] {TASKS[task]}")
    print(f"찾은 물체: {len(objects)}개  (H_MIN={fo.H_MIN} mm, MIN_AREA={fo.MIN_AREA} px)")
    print(" #      u      v  높이(mm)  면적(px)")
    for i, o in enumerate(objects):
        print(f"{i:2d} {o['u']:6.1f} {o['v']:6.1f} {o['height']:9.1f} {o['area']:9.0f}")
    match = len(objects) == expected
    print(f"예상 {expected}개 → 실제 {len(objects)}개: {'맞음' if match else '틀림 (이유를 조원과 말해 본다)'}")
    if ref is not None and objects:
        top = max(o["height"] for o in objects)
        print(f"가장 높은 물체 {top:.1f} mm, 자 {ref:.1f} mm, 오차 {top - ref:+.1f} mm")
    cv2.imwrite(str(cap / f"scene_{task}.png"), fo.draw(color, objects))
    row = {"task": task, "expected": expected, "count": len(objects), "match": "맞음" if match else "틀림", "h_min_mm": fo.H_MIN,
           "min_area_px": fo.MIN_AREA, "heights_mm": " ".join(f"{o['height']:.1f}" for o in objects),
           "areas_px": " ".join(f"{o['area']:.0f}" for o in objects), "valid_pct": round(100 * float(valid.mean()), 1),
           "ref_mm": "" if ref is None else ref}
    log = cap / "scene_runs.csv"
    rows = []
    if log.exists():
        with log.open(newline="", encoding="utf-8") as f:
            rows = [r for r in csv.DictReader(f) if r["task"] != task]
    rows.append(row)
    with log.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    print(f"저장: {cap.as_posix()}/scene_{task}.png, {log.as_posix()}")


if __name__ == "__main__":
    main()
