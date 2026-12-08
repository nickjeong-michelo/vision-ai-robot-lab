"""D1 2_capture — 컬러 영상과 depth map을 한 번 찍어 저장하고, 저장한 값이 그대로인지 확인한다.

실행: python 2_capture.py
결과: captures/color.png, captures/depth.tiff, captures/depth_vis.png
- 빈칸 1은 t08_save_tiff.py와 같은 내용이다. 빈칸 2는 t05_nan.py의 NaN 찾기를 이용해 비율을 구한다.
"""

from pathlib import Path

import cv2
import numpy as np
from mecheye.area_scan_3d_camera import Camera, Frame2DAnd3D
from mecheye.area_scan_3d_camera_utils import find_and_connect
from mecheye.shared import show_error

SAVE_DIR = Path("captures")


def depth_to_color(depth: np.ndarray) -> np.ndarray:
    """depth map(mm)을 눈으로 볼 수 있는 컬러 영상으로 바꾼다. 측정 못 한 픽셀은 검은색."""
    valid = np.isfinite(depth) & (depth > 0)
    scaled = np.zeros(depth.shape, np.uint8)
    if valid.any():
        near, far = depth[valid].min(), depth[valid].max()
        scaled[valid] = ((depth[valid] - near) / max(far - near, 1e-6) * 255).astype(np.uint8)
    vis = cv2.applyColorMap(scaled, cv2.COLORMAP_JET)
    vis[~valid] = 0
    return vis


def main() -> None:
    camera = Camera()
    if not find_and_connect(camera):  # 찾은 카메라 목록을 보여 주고 번호를 입력받는다
        return
    try:
        frame = Frame2DAnd3D()
        status = camera.capture_2d_and_3d(frame)  # 컬러와 depth를 한 번에 찍는다
        if not status.is_ok():
            show_error(status)
            return
        color = frame.frame_2d().get_color_image().data()  # H x W x 3, uint8 (BGR)
        depth = frame.frame_3d().get_depth_map().data()  # H x W, float32, 단위 mm
    finally:
        camera.disconnect()

    print("컬러 영상 크기:", color.shape, color.dtype)
    print("depth map 크기:", depth.shape, depth.dtype)

    SAVE_DIR.mkdir(exist_ok=True)
    cv2.imwrite(str(SAVE_DIR / "color.png"), color)
    cv2.imwrite(str(SAVE_DIR / "depth.tiff"), depth)  # float32 그대로 저장 (mm 값 보존)
    cv2.imwrite(str(SAVE_DIR / "depth_vis.png"), depth_to_color(depth))
    print("저장:", SAVE_DIR.resolve())

    # TODO(빈칸 1): 저장한 depth를 값 그대로 다시 읽는 옵션을 넣는다.
    back = cv2.imread(str(SAVE_DIR / "depth.tiff"), ____)
    print("다시 읽은 값이 같은가:", np.array_equal(depth, back, equal_nan=True))
    # TODO(빈칸 2): 못 잰 픽셀(NaN)의 비율을 구한다.
    nan_ratio = ____
    print(f"못 잰 픽셀: {nan_ratio:.1%}")


if __name__ == "__main__":
    main()
