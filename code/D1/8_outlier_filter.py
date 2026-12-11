"""D1 8_outlier_filter — 점군에 이상치(공중에 뜬 점)를 일부러 섞고, SOR와 ROR가 섞은 점을 얼마나 지우고 원래 점을 얼마나 잃는지 센다.

실행: python 8_outlier_filter.py   (captures/cloud_off.ply, 없으면 captures/cloud.ply. 실습 5, 실습 2에서 3_depth_to_ply.py가 만든 파일. 카메라 없이 된다)
연습: python 8_outlier_filter.py sample   (python 0_make_sample.py, python 3_depth_to_ply.py sample을 먼저 실행해 만든 captures/sample/cloud.ply)
결과: 방법별 지운 이상치·잃은 원래 점·걸린 시간 표, open3d 창(남은 점 회색, 지운 점 빨강, q로 닫으면 다음 방법), 수치 captures/outlier_filter.json
      연습이면 captures/sample/outlier_filter.json
- SOR(Statistical Outlier Removal): 이웃 점까지의 평균 거리가 전체 평균보다 표준편차의 몇 배 넘게 멀면 지운다. 점이 드문 곳은 모두 지운다.
- ROR(Radius Outlier Removal): 반지름 안의 이웃 점이 정한 개수보다 적으면 지운다. 가장자리의 원래 점도 이웃이 적어 지워질 수 있다.
- 두 함수는 (남긴 점군, 남긴 점 번호 리스트)를 돌려준다. 지운 점은 번호가 리스트에 없는 점이다.
- 빈칸 1은 t22_outlier.py와 같은 SOR 호출, 빈칸 2는 ROR 호출이다.
"""

import json
import sys
import time
from pathlib import Path

import numpy as np
import open3d as o3d

if "_" * 4 in Path(__file__).read_text(encoding="utf-8"):
    raise SystemExit("빈칸을 먼저 채우세요. 빈칸 1은 t22_outlier.py의 SOR 줄과 같습니다.")

SOR_NEIGHBORS = 20  # 점마다 보는 이웃 수. 키우면 판정이 안정되지만 느려진다
SOR_STD = 2.0  # 평균 거리가 전체 평균보다 표준편차의 몇 배 넘게 멀면 지운다. 줄이면 더 많이 지운다
ROR_RADIUS_MM = 5.0  # 이웃을 세는 반지름(mm). 줄이면 가장자리의 원래 점을 더 많이 잃는다
ROR_POINTS = 8  # 반지름 안에 이 수보다 이웃이 적으면 지운다
OUTLIER_RATIO = 0.01  # 원래 점 수의 몇 %를 이상치로 섞을지
SEED = 0  # 섞는 자리를 항상 같게 하려고 고정한 값

PRACTICE = len(sys.argv) > 1 and sys.argv[1] == "sample"
OUT_DIR = Path("captures/sample") if PRACTICE else Path("captures")


def find_cloud():
    """읽을 점군 파일 경로를 고른다."""
    names = ["cloud.ply"] if PRACTICE else ["cloud_off.ply", "cloud.ply"]
    for name in names:
        if (OUT_DIR / name).exists():
            return OUT_DIR / name
    hint = "python 0_make_sample.py, python 3_depth_to_ply.py sample을 먼저 실행하세요." if PRACTICE else "실습 5에서 python 3_depth_to_ply.py smoothing=off로 만든 파일입니다."
    raise SystemExit(f"{OUT_DIR.as_posix()}에 {' 또는 '.join(names)}가 없습니다. {hint} 터미널이 code/D1 폴더인지도 확인하세요.")


def add_outliers(points):
    """점군 앞쪽 범위 안 공중(카메라와 물체 사이)에 이상치를 섞어 (전체 점, 원래 점 수)를 돌려준다."""
    rng = np.random.default_rng(SEED)
    count = max(1, round(len(points) * OUTLIER_RATIO))
    low, high = points.min(axis=0), points.max(axis=0)
    fliers = np.empty((count, 3))
    fliers[:, 0] = rng.uniform(low[0], high[0], count)
    fliers[:, 1] = rng.uniform(low[1], high[1], count)
    fliers[:, 2] = rng.uniform(low[2] * 0.5, low[2] * 0.95, count)  # 가장 가까운 점보다 더 카메라 쪽
    return np.vstack([points, fliers]), len(points)


def run_sor(cloud):
    """SOR를 걸어 남긴 점 번호를 돌려준다."""
    # TODO(빈칸 1): remove_statistical_outlier(이웃 수, 표준편차 배수). t22와 같다
    _, kept = ____
    return kept


def run_ror(cloud):
    """ROR를 걸어 남긴 점 번호를 돌려준다."""
    # TODO(빈칸 2): remove_radius_outlier(이웃 최소 개수, 반지름). 위쪽 상수 ROR_POINTS, ROR_RADIUS_MM을 쓴다
    _, kept = ____
    return kept


def show(points, kept, title):
    """남은 점은 회색, 지운 점은 빨강으로 한 창에 보여 준다."""
    colors = np.full((len(points), 3), 0.6)
    gone = np.ones(len(points), dtype=bool)
    gone[kept] = False
    colors[gone] = (1.0, 0.0, 0.0)
    view = o3d.geometry.PointCloud()
    view.points = o3d.utility.Vector3dVector(points)
    view.colors = o3d.utility.Vector3dVector(colors)
    o3d.visualization.draw_geometries([view], window_name=title)


def main() -> None:
    path = find_cloud()
    original = np.asarray(o3d.io.read_point_cloud(str(path)).points)
    points, n_original = add_outliers(original)
    n_fliers = len(points) - n_original
    print(f"{path.as_posix()}: 원래 점 {n_original:,}개, 섞은 이상치 {n_fliers:,}개 ({OUTLIER_RATIO:.0%}, 시드 {SEED})")
    cloud = o3d.geometry.PointCloud()
    cloud.points = o3d.utility.Vector3dVector(points)

    results = {}
    print(f"{'방법':<26}{'지운 이상치':>14}{'잃은 원래 점':>14}{'걸린 시간':>10}")
    for name, run in (("SOR", run_sor), ("ROR", run_ror)):
        start = time.perf_counter()
        kept = np.asarray(run(cloud), dtype=int)
        seconds = time.perf_counter() - start
        gone = np.ones(len(points), dtype=bool)
        gone[kept] = False
        removed_fliers = int(gone[n_original:].sum())
        lost = int(gone[:n_original].sum())
        results[name] = {"removed_outliers": removed_fliers, "lost_original": lost, "seconds": round(seconds, 2), "kept": kept}
        label = f"SOR ({SOR_NEIGHBORS}, {SOR_STD})" if name == "SOR" else f"ROR ({ROR_RADIUS_MM} mm, {ROR_POINTS})"
        print(f"{label:<26}{f'{removed_fliers:,}/{n_fliers:,}':>14}{lost:>14,}{seconds:>9.2f}초")

    summary = {"cloud": path.as_posix(), "original": n_original, "outliers": n_fliers, "seed": SEED,
               "sor": {"neighbors": SOR_NEIGHBORS, "std": SOR_STD}, "ror": {"radius_mm": ROR_RADIUS_MM, "points": ROR_POINTS}}
    for name, r in results.items():
        summary[name.lower()] = {**summary[name.lower()], **{k: v for k, v in r.items() if k != "kept"}}
    (OUT_DIR / "outlier_filter.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("저장:", (OUT_DIR / "outlier_filter.json").resolve())

    print("open3d 창: 회색 = 남긴 점, 빨강 = 지운 점. q로 닫으면 다음 방법이 뜬다")
    for name, r in results.items():
        show(points, r["kept"], f"{name}: 회색 남김, 빨강 지움")


if __name__ == "__main__":
    main()
