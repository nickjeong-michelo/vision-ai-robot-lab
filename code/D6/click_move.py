"""홈 포즈에서 찍은 화면을 클릭하면 그 점의 X, Y로 끝단을 보낸다. 높이는 홈 포즈에서 DOWN_MM만큼 내려간 곳(최저 허용 높이 아래로는 안 간다).

실행: python click_move.py        연습 로봇: 카메라 화면과 목표 좌표만 본다. 로봇은 움직이지 않는다
      python click_move.py real   실제 로봇 HCR-3A (비상정지 버튼 옆에 한 사람)
창: 클릭 = 목표 고르기, y = 그 목표로 이동, r = 화면 다시 찍기, q/Esc = 끝
- 좌표 변환은 2_to_base.py, 이동과 안전 검사(작업 범위, 최저 높이, 속도, 비상정지)는 robot_io.move_to를 그대로 쓴다
- 도착하면 Enter로 홈 포즈에 돌아온다(곧게 올린 뒤 관절 이동). 사진은 늘 홈 포즈에서 찍는다
필요: intrinsics.json, T_base_cam.json, robot.json (1_save_home.py real)
"""

import importlib
import sys

import cv2
import numpy as np

import robot_io

to_base = importlib.import_module("2_to_base")
DOWN_MM = 200.0  # 홈 포즈에서 내려갈 높이
SPEED_MM_S = 20.0  # robot.json의 speed_max_mm_s 이하
WIN = "click_move"


def depth_at(depth: np.ndarray, u: int, v: int, half: int = 3) -> float | None:
    """(u, v) 둘레 7×7 안에서 depth가 있는 픽셀의 중앙값(mm). 하나도 없으면 None."""
    patch = depth[max(v - half, 0):v + half + 1, max(u - half, 0):u + half + 1]
    good = patch[np.isfinite(patch) & (patch > 0)]
    return float(np.median(good)) if good.size else None


def target_z(home_tip_z: float, z_min: float) -> float:
    """손가락 끝 Z: 홈 포즈의 손가락 끝에서 DOWN_MM 아래. 최저 허용 높이(손가락 끝 기준) 아래로는 안 간다."""
    return max(home_tip_z - DOWN_MM, z_min)


def main() -> None:
    real = sys.argv[1:] == ["real"]
    if sys.argv[1:] not in ([], ["real"]):
        raise SystemExit("실행: python click_move.py (연습) | python click_move.py real")
    limits = robot_io.load_limits()
    if limits.home_pose is None:
        raise SystemExit("robot.json에 홈 포즈가 없습니다. python 1_save_home.py real을 먼저 실행하세요.")
    k = to_base.load_intrinsics()
    t_base_cam, practice = to_base.load_extrinsic()
    if real and practice:
        raise SystemExit("T_base_cam.json이 연습 파일입니다. python 1_save_home.py real로 만든 파일이 필요합니다.")
    if real and limits.tool_offset_mm <= 0:
        raise SystemExit("robot.json의 tool_offset_mm가 0입니다. 그리퍼가 달려 있으면 플랜지를 손가락 끝으로 보고 작업대에 부딪힐 수 있어 움직이지 않습니다. "
                         "그리퍼 길이(robot_template.json의 값)를 넣고 python 1_save_home.py real로 최저 높이를 다시 정하세요.")
    home_tip_z = robot_io.to_tip(limits, limits.home_pose).z_mm  # robot.json의 홈 포즈는 플랜지 자세다
    z = target_z(home_tip_z, limits.z_min_mm)
    note = "" if z == home_tip_z - DOWN_MM else f" (홈 −{DOWN_MM:.0f} mm는 최저 허용 높이 {limits.z_min_mm:.1f} mm보다 낮아 여기로 올림)"
    print(f"목표 높이: 손가락 끝 Z {z:.1f} mm (홈 포즈 손가락 끝 {home_tip_z:.1f} mm, 그리퍼 {limits.tool_offset_mm:.0f} mm){note}")

    from mecheye.area_scan_3d_camera import Camera, Frame2DAnd3D
    from mecheye.area_scan_3d_camera_utils import find_and_connect

    camera = Camera()
    if not find_and_connect(camera):
        raise SystemExit("카메라에 연결하지 못했습니다.")
    robot = robot_io.connect(real, limits)
    clicked: list[tuple[int, int]] = []
    cv2.namedWindow(WIN, cv2.WINDOW_NORMAL)

    def on_mouse(event, x, y, *_):
        if event == cv2.EVENT_LBUTTONDOWN:
            clicked[:] = [(x, y)]

    cv2.setMouseCallback(WIN, on_mouse)
    try:
        if real:
            input("비상정지 버튼 옆에 한 사람이 서 있고 로봇 주변이 비었으면 Enter > ")
        robot_io.require_home(robot, limits)  # 홈이 아니면 홈으로 돌려놓고 멈춘다(카메라 위치가 달라 좌표가 틀린다)
        shoot = True
        pose = None
        while True:
            if shoot:
                frame = Frame2DAnd3D()
                if not camera.capture_2d_and_3d(frame).is_ok():
                    raise SystemExit("촬영 실패")
                color = frame.frame_2d().get_color_image().data().copy()
                depth = frame.frame_3d().get_depth_map().data()
                clicked.clear()
                pose, shoot = None, False
            view = color.copy()
            if clicked and pose is None:
                u, v = clicked[0]
                d = depth_at(depth, u, v)
                if d is None:
                    print(f"({u}, {v})에 depth가 없습니다. 다른 곳을 클릭하세요.")
                    clicked.clear()
                else:
                    p = to_base.camera_to_base(t_base_cam, to_base.pixel_to_camera(u, v, d, k))
                    pose = robot_io.Pose(float(p[0]), float(p[1]), z, limits.tool_rotation_deg)
                    print(f"클릭 ({u}, {v})  depth {d:.1f} mm → 베이스 X {p[0]:.1f}  Y {p[1]:.1f}  (그 점 Z {p[2]:.1f})  목표 Z {z:.1f}. y = 이동")
                    try:
                        robot_io.check_pose(limits, pose, SPEED_MM_S)
                    except robot_io.SafetyError as e:
                        print(f"  이 목표로는 못 갑니다: {e}")
                        pose = None
                        clicked.clear()
            if clicked:
                cv2.drawMarker(view, clicked[0], (0, 0, 255) if pose else (0, 200, 255), cv2.MARKER_CROSS, 40, 3)
            cv2.imshow(WIN, view)
            key = cv2.waitKey(30) & 0xFF
            if key in (ord("q"), 27):
                break
            if key == ord("r"):
                shoot = True
            if key == ord("y") and pose is not None:
                robot_io.move_to(robot, limits, pose, SPEED_MM_S)
                print("도착.")
                if real:
                    input("Enter를 누르면 홈 포즈로 돌아갑니다(곧게 올린 뒤 관절 이동) > ")
                robot_io.move_home(robot, limits)
                print("홈 포즈로 돌아왔습니다. 화면을 다시 찍습니다.")
                shoot = True
    except robot_io.SafetyError as e:
        raise SystemExit(f"안전 검사: {e}") from None
    finally:
        cv2.destroyAllWindows()
        robot.close()
        camera.disconnect()


if __name__ == "__main__":
    assert target_z(255.6, 107.9) == 107.9 and target_z(400.0, 107.9) == 200.0  # 자체 검사: 최저 높이 아래로 안 간다
    main()
