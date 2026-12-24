"""카메라 화면을 라이브로 본다. 물체 배치를 맞출 때 쓴다. 저장은 하지 않는다.

실행: python live_view.py   (창에서 q 또는 Esc로 끝낸다)
2D만 찍어서 3D 촬영보다 빠르다.
"""

import cv2
from mecheye.area_scan_3d_camera import Camera, Frame2D
from mecheye.area_scan_3d_camera_utils import find_and_connect
from mecheye.shared import show_error


def main() -> None:
    camera = Camera()
    if not find_and_connect(camera):
        return
    cv2.namedWindow("live", cv2.WINDOW_NORMAL)
    try:
        frame = Frame2D()
        while True:
            status = camera.capture_2d(frame)
            if not status.is_ok():
                show_error(status)
                break
            cv2.imshow("live", frame.get_color_image().data())
            if cv2.waitKey(1) & 0xFF in (ord("q"), 27):
                break
    finally:
        cv2.destroyAllWindows()
        camera.disconnect()


if __name__ == "__main__":
    main()
