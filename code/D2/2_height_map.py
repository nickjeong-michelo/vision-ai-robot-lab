"""D2 실습 2 — 바닥 depth에서 지금 depth를 빼 높이 맵을 만들고, 클릭한 점의 높이를 출력한다.

실행: python 2_height_map.py   (1_capture_pair.py 또는 0_make_sample.py를 먼저 실행한다)
조작: 왼쪽 클릭 = 그 점의 높이 출력, q 또는 Esc = 종료
결과: captures/height_vis.png
- 빈칸 1은 t04_valid.py의 두 줄을 합친 것, 빈칸 2는 t05_where.py에서 채운 줄과 같다.
"""

import cv2
import numpy as np

FLOOR_PATH = "captures/floor_depth.tiff"
SCENE_PATH = "captures/scene_depth.tiff"


def make_height(floor: np.ndarray, depth: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """높이 맵(mm)과, 바닥·장면 둘 다 측정된 픽셀 표시(valid)를 돌려준다."""
    # TODO(빈칸 1): floor와 depth가 둘 다 NaN이 아닌 칸은 True. t04의 두 줄을 합친 것과 같다.
    valid = ____ & (floor > 0) & (depth > 0)
    # TODO(빈칸 2): valid인 칸은 floor - depth(바닥보다 가까운 만큼), 아닌 칸은 0. t05와 같다.
    height = ____.astype(np.float32)
    return height, valid


def height_to_color(height: np.ndarray, valid: np.ndarray) -> np.ndarray:
    """높이 맵을 눈으로 볼 수 있게 바꾼다. 0 mm = 파랑, 가장 높은 곳 = 빨강, 측정 못 한 점 = 검정."""
    top = max(float(height.max()), 1.0)
    scaled = (np.clip(height, 0, top) / top * 255).astype(np.uint8)
    vis = cv2.applyColorMap(scaled, cv2.COLORMAP_JET)
    vis[~valid] = 0
    return vis


def main() -> None:
    floor = cv2.imread(FLOOR_PATH, cv2.IMREAD_UNCHANGED)
    depth = cv2.imread(SCENE_PATH, cv2.IMREAD_UNCHANGED)
    if floor is None or depth is None:
        raise SystemExit("captures 폴더에 floor_depth.tiff, scene_depth.tiff가 없습니다. 1_capture_pair.py를 먼저 실행하세요.")
    if floor.shape != depth.shape:
        raise SystemExit(f"바닥 {floor.shape}와 장면 {depth.shape} 크기가 다릅니다. 강사에게 알려 주세요.")

    height, valid = make_height(floor, depth)
    print(f"가장 높은 점: {height.max():.1f} mm")
    vis = height_to_color(height, valid)
    cv2.imwrite("captures/height_vis.png", vis)

    def on_click(event, u, v, flags, param):
        if event != cv2.EVENT_LBUTTONDOWN:
            return
        if not valid[v, u]:
            print(f"u={u}, v={v}: depth를 측정하지 못한 픽셀")
            return
        print(f"u={u}, v={v}, 높이={height[v, u]:.1f} mm")
        cv2.circle(vis, (u, v), 5, (255, 255, 255), -1)
        cv2.putText(vis, f"{height[v, u]:.0f}mm", (u + 8, v - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

    cv2.namedWindow("height", cv2.WINDOW_NORMAL)
    cv2.setMouseCallback("height", on_click)
    while True:
        cv2.imshow("height", vis)
        if cv2.waitKey(30) in (ord("q"), 27):
            break
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
