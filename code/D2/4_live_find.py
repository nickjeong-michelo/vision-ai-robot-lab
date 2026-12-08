"""D2 실습 5 — 카메라로 계속 찍으며 3_find_objects.py의 find_objects로 물체를 찾아 보여 준다.

실행: python 4_live_find.py   (1_capture_pair.py로 바닥을 먼저 찍는다)
조작: ] = H_MIN 1 mm 올리기, [ = 1 mm 내리기 (3_find_objects.py 파일 값은 그대로다)
      s = 지금 화면 저장, q 또는 Esc = 종료
결과: captures/live_000.png, live_001.png …
- 빈칸 1은 3_find_objects.py의 함수를 부르는 줄이다. 3_find_objects.py의 빈칸을 먼저 채운다.
"""

import importlib

import cv2
from mecheye.area_scan_3d_camera import Camera, Frame2DAnd3D
from mecheye.area_scan_3d_camera_utils import find_and_connect
from mecheye.shared import show_error

fo = importlib.import_module("3_find_objects")  # 파일 이름이 숫자로 시작해 import 문으로는 읽지 못한다
FLOOR_PATH = "captures/floor_depth.tiff"


def capture(camera: Camera):
    """컬러와 depth를 한 번 찍는다. 실패하면 None."""
    frame = Frame2DAnd3D()
    status = camera.capture_2d_and_3d(frame)
    if not status.is_ok():
        show_error(status)
        return None
    color = frame.frame_2d().get_color_image().data()  # H x W x 3, uint8 (BGR)
    depth = frame.frame_3d().get_depth_map().data()  # H x W, float32, 단위 mm
    return color, depth


def main() -> None:
    floor = cv2.imread(FLOOR_PATH, cv2.IMREAD_UNCHANGED)
    if floor is None:
        raise SystemExit("captures/floor_depth.tiff가 없습니다. 1_capture_pair.py를 먼저 실행하세요.")
    camera = Camera()
    if not find_and_connect(camera):
        return
    saved = 0
    cv2.namedWindow("live", cv2.WINDOW_NORMAL)
    try:
        while True:
            shot = capture(camera)
            if shot is None:
                break
            color, depth = shot
            if floor.shape != depth.shape:
                raise SystemExit(f"바닥 {floor.shape}와 장면 {depth.shape} 크기가 다릅니다. 강사에게 알려 주세요.")
            # TODO(빈칸 1): 3_find_objects.py의 find_objects로 (물체 목록, 마스크)를 구한다. 모듈 이름은 fo다.
            objects, mask = ____
            view = fo.draw(color, objects)
            cv2.putText(view, f"{len(objects)} objects  H_MIN={fo.H_MIN:.0f}mm", (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 255), 3)
            cv2.imshow("live", view)
            key = cv2.waitKey(1)
            if key in (ord("q"), 27):
                break
            if key == ord("]"):
                # TODO(빈칸 2): fo.H_MIN을 1 mm 올린다. find_objects가 부를 때마다 이 값을 읽는다.
                ____
            if key == ord("["):
                fo.H_MIN = max(fo.H_MIN - 1.0, 1.0)
            if key == ord("s"):
                path = f"captures/live_{saved:03d}.png"
                cv2.imwrite(path, view)
                print(f"저장: {path}  물체 {len(objects)}개, H_MIN={fo.H_MIN:.0f} mm")
                saved += 1
    finally:
        camera.disconnect()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
