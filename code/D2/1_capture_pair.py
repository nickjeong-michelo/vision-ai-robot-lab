"""D2 실습 1 — 빈 작업대(바닥)와 물체를 놓은 장면을 찍어 저장한다.

실행: python 1_capture_pair.py
- captures/floor_depth.tiff가 없으면 빈 작업대를 먼저 찍고, 이어서 물체 장면을 찍는다
- 있으면 물체 장면만 찍는다 (찍어 둔 바닥을 계속 쓴다)
- 빈칸은 t03_exists.py에서 채운 줄과 같다.
- 실행할 때마다 바닥 depth를 네 구석과 가운데에서 출력하고 captures/floor_points.json에 저장한다.
카메라나 작업대가 움직였으면 captures/floor_depth.tiff를 지우고 다시 실행한다.
결과: captures/floor_depth.tiff, captures/scene_color.png, captures/scene_depth.tiff, captures/floor_points.json
"""

import json
from pathlib import Path

import cv2
import numpy as np
from mecheye.area_scan_3d_camera import Camera, Frame2DAnd3D
from mecheye.area_scan_3d_camera_utils import find_and_connect
from mecheye.shared import show_error

SAVE_DIR = Path("captures")
FLOOR = SAVE_DIR / "floor_depth.tiff"
PRACTICE_MARK = SAVE_DIR / "floor_is_practice.txt"  # 0_make_sample.py가 연습 바닥과 함께 만드는 표시
# 바닥 depth를 읽을 다섯 곳. (세로, 가로) 위치를 화면 크기의 비율로 적었다
POINTS = {"왼쪽 위": (0.05, 0.05), "오른쪽 위": (0.05, 0.95), "가운데": (0.5, 0.5),
          "왼쪽 아래": (0.95, 0.05), "오른쪽 아래": (0.95, 0.95)}
# floor_points.json에 쓰는 이름. POINTS와 같은 순서다
POINT_KEYS = ("left_top", "right_top", "center", "left_bottom", "right_bottom")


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


def print_floor(floor) -> None:
    """다섯 곳의 바닥 depth를 출력하고 floor_points.json에 저장한다. 한 곳은 21 x 21 칸의 중앙값(빈 픽셀 제외).

    21 x 21 칸이 모두 빈 픽셀이면 그곳 값은 null로 저장한다.
    """
    h, w = floor.shape
    saved = {}
    print("바닥 depth (mm, 작을수록 카메라에 가깝다)")
    for key, (name, (fv, fu)) in zip(POINT_KEYS, POINTS.items()):
        v, u = int(fv * (h - 1)), int(fu * (w - 1))
        patch = floor[max(v - 10, 0):v + 11, max(u - 10, 0):u + 11]
        good = patch[np.isfinite(patch) & (patch > 0)]
        value = float(np.median(good)) if good.size else None
        saved[f"{key}_mm"] = value
        print(f"  {name}: {value:.1f}" if value is not None else f"  {name}: 빈 픽셀")
    if None in saved.values():
        print("빈 픽셀인 곳이 있습니다. 화면에 작업대만 들어오게 카메라 각도를 맞추거나, 반사가 심한 바닥에는 무광 판을 깔고"
              f" {FLOOR}를 지운 뒤 다시 실행하세요.")
    (SAVE_DIR / "floor_points.json").write_text(json.dumps(saved, indent=2))


def main() -> None:
    camera = Camera()
    if not find_and_connect(camera):
        return
    SAVE_DIR.mkdir(exist_ok=True)
    try:
        # TODO(빈칸): 바닥 파일이 있는지 묻는다. t03과 같다.
        if not ____:
            input("작업대 위를 모두 치우고 Enter > ")
            shot = capture(camera)
            if shot is None:
                return
            cv2.imwrite(str(FLOOR), shot[1])  # float32 그대로 저장 (mm 값 보존)
            PRACTICE_MARK.unlink(missing_ok=True)
            print("저장:", FLOOR)
        else:
            print("찍어 둔 바닥을 쓴다:", FLOOR)
            if PRACTICE_MARK.exists():
                print("주의: 이 바닥은 0_make_sample.py가 만든 연습 바닥입니다. 실제 물체를 재려면 captures 폴더를 지우고 다시 실행하세요.")
        print_floor(cv2.imread(str(FLOOR), cv2.IMREAD_UNCHANGED))
        input("물체를 서로 떨어뜨려 놓고 Enter > ")
        shot = capture(camera)
        if shot is None:
            return
        cv2.imwrite(str(SAVE_DIR / "scene_color.png"), shot[0])
        cv2.imwrite(str(SAVE_DIR / "scene_depth.tiff"), shot[1])
        print("저장:", SAVE_DIR / "scene_color.png", SAVE_DIR / "scene_depth.tiff")
    finally:
        camera.disconnect()


if __name__ == "__main__":
    main()
