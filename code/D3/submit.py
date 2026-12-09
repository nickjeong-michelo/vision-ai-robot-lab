"""D3 제출 확인 — 오늘 낼 파일이 있는지 보고, 자로 잰 값을 넣는다.

실행: python submit.py   (code/D3 폴더에서. 카메라는 쓰지 않고 captures, blobs, labels, excluded, review 폴더만 읽는다)
"""

import math, re
from collections import Counter
from pathlib import Path

import numpy as np
# 칠판에서 옮기거나 자로 재서 숫자로 바꾼다.
CLASS_COUNT = None  # 개. 칠판의 클래스 수
TARGET_PER_CLASS = None  # 개. 칠판의 클래스마다 모을 목표 덩어리 수
OBJECTS_PER_SHOT = None  # 개. 한 장에 놓은 물체 수 (실습 2)
PLACED_EXCEPTIONS = {}  # {사진 번호: 개수}. 한 장에 놓은 수가 위와 다른 사진만, 예: {6: 8}
CLASS_HEIGHT_MM = {1: None, 2: None, 3: None, 4: None}  # mm. 자로 잰 클래스별 물체 높이 (실습 1, D2 실습 2처럼 잰다). 클래스 번호 순서
WORKSPACE_WIDTH_MM = None  # mm. 줄자로 잰 D5에서 물체를 놓을 범위의 가로 (실습 2)
WORKSPACE_HEIGHT_MM = None  # mm. 같은 범위의 세로

MISSING: list[str] = []


def unset_notice() -> None:
    unset = [k for k, v in (
        ("CLASS_COUNT", CLASS_COUNT), ("TARGET_PER_CLASS", TARGET_PER_CLASS), ("OBJECTS_PER_SHOT", OBJECTS_PER_SHOT),
        ("WORKSPACE_WIDTH_MM", WORKSPACE_WIDTH_MM), ("WORKSPACE_HEIGHT_MM", WORKSPACE_HEIGHT_MM)) if v is None]
    unset += [f"CLASS_HEIGHT_MM[{n}]" for n, v in CLASS_HEIGHT_MM.items() if v is None]
    if unset:
        print("아직 값을 넣지 않은 맨 위 변수:", ", ".join(unset))
        print("실습에서 값을 정하면 넣는다. 그 전에는 해당 줄이 없음으로 나오는 것이 정상이다.\n")


def show(label, value, lo, hi, unit=""):
    ok = isinstance(value, (int, float))
    status = "없음" if not ok else "통과" if lo <= value <= hi else "범위 밖"
    if status != "통과":
        MISSING.append(label)
    shown = f"{value:{'.0f' if unit in ('개', '장') else '.1f'}}{unit}" if ok else "-"
    print(f"  {status:<4} {label}: {shown}")


def check(label, ok, detail=""):
    if not ok:
        MISSING.append(label)
    print(f"  {'통과' if ok else '없음':<4} {label} {detail}".rstrip())


def shot_counts(folder: Path) -> Counter:
    """폴더 안 npz 파일 이름(s000_0.npz)에서 사진 이름별 덩어리 수를 센다."""
    return Counter(p.name.split("_")[0] for p in folder.rglob("*.npz"))


def h_min():
    path = Path("find_objects.py")
    m = re.search(r"^H_MIN\s*=\s*([\d.]+)", path.read_text(encoding="utf-8"), re.M) if path.exists() else None
    return float(m.group(1)) if m else None


def class_dirs() -> dict[int, Path]:
    dirs = Path("labels").glob("[0-9]*_*") if Path("labels").is_dir() else []
    return {int(d.name.split("_")[0]): d for d in dirs if d.is_dir()}


def lab1() -> None:
    print("실습 1. 라벨 기준서")
    dirs = class_dirs()
    check("labels/번호_이름 폴더", bool(dirs) and len(dirs) == CLASS_COUNT, f"{len(dirs)}개 (칠판 클래스 수 {CLASS_COUNT})")
    for n, d in sorted(dirs.items()):
        height = CLASS_HEIGHT_MM.get(n)
        show(f"{d.name} 높이 CLASS_HEIGHT_MM[{n}] (H_MIN {h_min()} mm보다 커야 한다)", height, h_min() or 1, 500, " mm")
        heights = [float(np.median(np.load(f)["height_mm"])) for f in d.glob("*.npz")]
        print(f"       덩어리 높이 중앙값 {np.median(heights):.1f} mm" if heights else "       덩어리 없음")


def lab2() -> None:
    print("실습 2. 사진 찍기")
    check("captures/floor_depth.tiff", Path("captures/floor_depth.tiff").exists())
    pairs = [p for p in Path("captures").glob("color_*.png") if p.with_name(p.name.replace("color", "depth").replace(".png", ".tiff")).exists()]
    need = math.ceil(CLASS_COUNT * TARGET_PER_CLASS / OBJECTS_PER_SHOT) if all([CLASS_COUNT, TARGET_PER_CLASS, OBJECTS_PER_SHOT]) else 1
    show(f"color와 depth 쌍 (필요 {need}장)", len(pairs), need, 10**4, "장")
    for name, value in (("가로 WORKSPACE_WIDTH_MM", WORKSPACE_WIDTH_MM), ("세로 WORKSPACE_HEIGHT_MM", WORKSPACE_HEIGHT_MM)):
        show(f"놓을 범위 {name}", value, 50, 3000, " mm")


def _size_mismatch(path: Path) -> bool:
    with np.load(path) as data:
        return data["color"].shape[:2] != data["mask"].shape


def lab3() -> None:
    print("실습 3. 덩어리 잘라 저장")
    shots = sorted(p.name[6:9] for p in Path("captures").glob("color_*.png"))
    total = sum((shot_counts(Path(d)) for d in ("blobs", "labels", "excluded")), Counter())
    uncut = [s for s in shots if total[f"s{s}"] == 0]
    check("사진마다 덩어리 1개 이상", bool(shots) and not uncut, f"(덩어리 없는 사진 {len(uncut)}장)")
    diff = [s for s in shots if total[f"s{s}"] != PLACED_EXCEPTIONS.get(int(s), OBJECTS_PER_SHOT)]
    if OBJECTS_PER_SHOT is None:
        print("       OBJECTS_PER_SHOT을 넣으면 덩어리 수가 놓은 물체 수와 다른 사진을 센다 (실습 2)")
    else:
        print(f"       덩어리 수가 놓은 물체 수와 다른 사진 {len(diff)}장 / 전체 {len(shots)}장 {diff[:3]}")
    bad = [f.name for d in ("blobs", "labels", "excluded") for f in Path(d).rglob("*.npz") if _size_mismatch(f)]
    check("덩어리 color·mask 크기 일치", not bad, f"(다른 파일 {len(bad)}개 {bad[:3]}. 2_crop_blobs.py 빈칸을 [행(y), 열(x)] 순서로 고치고 blobs 폴더를 지운 뒤 다시 실행)" if bad else "")


def lab4() -> None:
    print("실습 4. 라벨링")
    for n, d in sorted(class_dirs().items()):
        check(f"{d.name}에 덩어리 1개 이상", any(d.glob("*.npz")))
    left = sum(shot_counts(Path("blobs")).values())
    check("blobs에 남은 덩어리 0개", Path("labels").is_dir() and left == 0, f"({left}개 남음. 3_label_blobs.py로 라벨링)" if left else "")
    out = shot_counts(Path("excluded"))
    shots = {f.name[6:9] for f in Path("captures").glob("color_*.png")}
    print(f"       제외 {sum(out.values())}개, 그 덩어리가 든 사진 {len(out)}장, D4에 쓸 사진 {len(shots) - len(out)}장 / 전체 {len(shots)}장")


def lab5() -> None:
    print("실습 5. 점검")
    for n, d in sorted(class_dirs().items()):
        check(f"review/{d.name}.png", Path(f"review/{d.name}.png").exists())
    if any(Path("excluded").glob("*.npz")):
        check("review/excluded.png", Path("review/excluded.png").exists())
    counts = {d.name: len(list(d.glob("*.npz"))) for d in class_dirs().values()}
    if counts and TARGET_PER_CLASS:
        for name, c in counts.items():
            show(f"{name} 개수 (목표 {TARGET_PER_CLASS}개)", c, TARGET_PER_CLASS, 10**6, "개")
        low, high = min(counts, key=counts.get), max(counts, key=counts.get)
        short = sum(max(TARGET_PER_CLASS - c, 0) for c in counts.values())
        print(f"       가장 적은 {low} {counts[low]}개, 가장 많은 {high} {counts[high]}개, 모자란 수 합계 {short}개, 추가로 찍을 장수(대략) {math.ceil(short * len(counts) / OBJECTS_PER_SHOT) if OBJECTS_PER_SHOT else '-'}")


def main() -> None:
    if not Path("captures").is_dir():
        raise SystemExit("captures 폴더가 없습니다. code/D3 폴더에서 실행했는지 확인하세요.")
    unset_notice()
    for lab in (lab1, lab2, lab3, lab4, lab5):
        lab()
    print("모두 통과" if not MISSING else f"남은 항목 {len(MISSING)}개")


if __name__ == "__main__":
    main()
