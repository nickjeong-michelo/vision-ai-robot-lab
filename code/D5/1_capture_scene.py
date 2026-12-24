"""D5 실습 — 물체를 섞어 놓은 장면을 찍어 저장한다. D2 1_capture_pair.py와 같은 방식이다.

실행: python 1_capture_scene.py
      python 1_capture_scene.py new   빈 작업대부터 다시 찍어 floor_depth.tiff를 덮어쓴다(카메라나 작업대가 움직였을 때)
      python 1_capture_scene.py now   Enter를 기다리지 않고 장면을 바로 찍는다(D9 앱의 「자동으로 모두 옮기기」가 쓴다). floor_depth.tiff가 있어야 한다.
                                      카메라 번호도 묻지 않고, 앞서 번호로 고른 카메라(captures/camera.json)에 연결한다
- captures/floor_depth.tiff가 없으면 빈 작업대를 먼저 찍는다. 3_check_with_depth.py가 이 바닥을 쓴다
- 실행할 때마다 지난 scene_color.png, scene_depth.tiff를 먼저 지우고 장면을 새로 찍는다. 카메라 연결이나 촬영에 실패하면 장면 파일이 없어 2_pick_target.py가 멈춘다
촬영은 조에서 노트북 한 대로 하고, captures 폴더를 조원에게 나눈다.
결과: captures/floor_depth.tiff, captures/scene_color.png, captures/scene_depth.tiff
"""

import json
import sys
from pathlib import Path

import cv2
from mecheye.area_scan_3d_camera import Camera, CameraInfo, Frame2DAnd3D
from mecheye.area_scan_3d_camera_utils import find_and_connect
from mecheye.shared import show_error

SAVE_DIR = Path("captures")
FLOOR = SAVE_DIR / "floor_depth.tiff"
CAMERA_FILE = SAVE_DIR / "camera.json"  # 사람이 번호로 고른 카메라의 일련번호. now는 이 카메라에만 연결한다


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


def remember(camera: Camera) -> None:
    """연결한 카메라의 일련번호를 camera.json에 적는다."""
    info = CameraInfo()
    if camera.get_camera_info(info).is_ok():
        CAMERA_FILE.write_text(json.dumps({"serial_number": info.serial_number}), encoding="utf-8")


def connect_saved() -> Camera:
    """번호를 묻지 않고 연결한다. 고른 적이 있으면 그 카메라, 없으면 한 대만 보일 때 그 카메라다. 다른 조 카메라에 잘못 붙지 않게 그 밖에는 멈춘다."""
    found = Camera.discover_cameras()
    ask = "code/D5에서 python 1_capture_scene.py를 한 번 실행해 우리 카메라 번호를 고르세요."
    if not found:
        raise SystemExit("카메라를 찾지 못했습니다. 전원과 케이블을 확인하세요.")
    if CAMERA_FILE.exists():
        serial = json.loads(CAMERA_FILE.read_text(encoding="utf-8"))["serial_number"]
        found = [c for c in found if c.serial_number == serial]
        if not found:
            raise SystemExit(f"앞서 고른 카메라(일련번호 {serial})가 보이지 않습니다. 전원과 케이블을 확인하세요. 카메라를 바꿨으면 {ask}")
    if len(found) > 1:
        raise SystemExit(f"카메라가 {len(found)}대 보여 어느 것이 우리 카메라인지 모릅니다. {ask}")
    camera = Camera()
    status = camera.connect(found[0])
    if not status.is_ok():
        show_error(status)
        raise SystemExit("카메라에 연결하지 못했습니다. 다른 프로그램(Mech-Eye Viewer 등)이 카메라를 쓰고 있으면 끄세요.")
    return camera


def clear_scene() -> None:
    """촬영에 실패했을 때 지난 장면으로 다음 단계가 돌지 않게 먼저 지운다."""
    for name in ("scene_color.png", "scene_depth.tiff"):
        (SAVE_DIR / name).unlink(missing_ok=True)


def prepare_now() -> None:
    """now로 찍기 전 확인: 빈 작업대 사진이 있어야 한다."""
    clear_scene()
    if not FLOOR.exists():
        raise SystemExit("빈 작업대 사진(captures/floor_depth.tiff)이 없습니다. 작업대를 비우고 python 1_capture_scene.py new를 먼저 실행하세요.")


def shoot(camera: Camera) -> bool:
    """장면을 찍어 저장한다. 찍지 못하면 False."""
    shot = capture(camera)
    if shot is None:
        return False
    cv2.imwrite(str(SAVE_DIR / "scene_color.png"), shot[0])
    cv2.imwrite(str(SAVE_DIR / "scene_depth.tiff"), shot[1])
    print("저장:", SAVE_DIR / "scene_color.png", SAVE_DIR / "scene_depth.tiff")
    return True


def main() -> None:
    if sys.argv[1:] not in ([], ["new"], ["now"]):
        raise SystemExit(f"'{' '.join(sys.argv[1:])}'는 쓸 수 없다. 장면만 찍기는 python 1_capture_scene.py, 빈 작업대부터 다시 찍기는 python 1_capture_scene.py new, Enter 없이 바로 찍기는 python 1_capture_scene.py now")
    if sys.argv[1:] == ["now"]:
        prepare_now()
        camera = connect_saved()
        try:
            shoot(camera)
        finally:
            camera.disconnect()
        return
    clear_scene()
    camera = Camera()
    if not find_and_connect(camera):
        return
    SAVE_DIR.mkdir(exist_ok=True)
    try:
        remember(camera)
        if sys.argv[1:] == ["new"] or not FLOOR.exists():
            input("작업대 위를 모두 치우고 Enter > ")
            shot = capture(camera)
            if shot is None:
                return
            cv2.imwrite(str(FLOOR), shot[1])  # float32 그대로 저장 (mm 값 보존)
            print("저장:", FLOOR)
        input("물체를 섞어 놓되 서로 떨어뜨리고 Enter > ")
        shoot(camera)
    finally:
        camera.disconnect()


if __name__ == "__main__":
    main()
