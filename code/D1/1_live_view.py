"""D1 1_live_view — 컬러와 depth를 계속 찍어 두 창에 보여 준다.

실행: python 1_live_view.py
조작: q 또는 Esc = 종료
- 빈칸 두 줄은 t04_normalize.py, t06_colormap.py에서 채운 줄과 같다.
"""

import cv2
import numpy as np
from mecheye.area_scan_3d_camera import Camera, Frame2DAnd3D
from mecheye.area_scan_3d_camera_utils import find_and_connect
from mecheye.shared import show_error

NEAR, FAR = 300.0, 600.0  # 표시 범위 (mm). NANO-GL 측정 거리


def depth_to_view(depth: np.ndarray) -> np.ndarray:
    """depth(mm)를 컬러맵 영상으로 바꾼다. 못 잰 픽셀은 검정."""
    valid = np.isfinite(depth) & (depth > 0)
    # TODO(빈칸 1): NEAR는 0, FAR는 255가 되게 바꾼다. t04와 같다.
    scaled = np.clip(____, 0, 255)
    view = cv2.applyColorMap(np.nan_to_num(scaled).astype(np.uint8), cv2.COLORMAP_JET)
    # TODO(빈칸 2): 못 잰 픽셀을 검정으로 칠한다. t06과 같다.
    view[____] = 0
    return view


def main() -> None:
    camera = Camera()
    if not find_and_connect(camera):  # 찾은 카메라 목록을 보여 주고 번호를 입력받는다
        return
    cv2.namedWindow("color", cv2.WINDOW_NORMAL)
    cv2.namedWindow("depth", cv2.WINDOW_NORMAL)
    count = 0
    try:
        while True:
            frame = Frame2DAnd3D()
            status = camera.capture_2d_and_3d(frame)
            if not status.is_ok():
                show_error(status)
                break
            color = frame.frame_2d().get_color_image().data()
            depth = frame.frame_3d().get_depth_map().data()
            count += 1
            cv2.imshow("color", color)
            cv2.imshow("depth", depth_to_view(depth))
            if cv2.waitKey(1) in (ord("q"), 27):
                break
    finally:
        camera.disconnect()
        cv2.destroyAllWindows()
    print("찍은 장 수:", count)


if __name__ == "__main__":
    main()
