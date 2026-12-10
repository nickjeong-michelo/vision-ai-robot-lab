"""D2 실습 5 — 카메라로 실시간으로 찍으며 3_find_objects.py의 find_objects로 물체를 찾아 보여 준다.

실행: python 4_live_find.py   (1_capture_pair.py로 바닥을 먼저 찍는다)
조작: ] = H_MIN 1 mm 올리기, [ = 1 mm 내리기 (3_find_objects.py 파일 값은 그대로다)
      s = 지금 화면 저장, a~h = 확인 실험 a~h의 화면 저장, q 또는 Esc = 종료
결과: captures/live_000.png, live_001.png …, captures/live_a.png ~ live_h.png, captures/live_log.csv
- a~h 키는 화면을 live_<글자>.png로 저장하고, 실험 글자·찾은 개수·H_MIN·각도를 live_log.csv 끝에 덧붙인다.
- 빈칸 1은 3_find_objects.py의 함수를 부르는 줄이고, 빈칸 2는 ] 키로 H_MIN을 올리는 줄이다. 3_find_objects.py의 빈칸도 먼저 채운다.
"""

import csv
import importlib
from pathlib import Path

import cv2
from mecheye.area_scan_3d_camera import Camera, Frame2DAnd3D
from mecheye.area_scan_3d_camera_utils import find_and_connect
from mecheye.shared import show_error

fo = importlib.import_module("3_find_objects")  # 파일 이름이 숫자로 시작해 import 문으로는 읽지 못한다
FLOOR_PATH = "captures/floor_depth.tiff"
LOG_PATH = Path("captures/live_log.csv")
EXPERIMENT_KEYS = "abcdefgh"  # README 실습 5 실험 표의 실험 글자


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


def log_experiment(letter: str, view, objects: list[dict]) -> None:
    """실험 화면을 live_<글자>.png로 저장하고, 개수·H_MIN·각도를 live_log.csv 끝에 덧붙인다."""
    cv2.imwrite(f"captures/live_{letter}.png", view)
    new = not LOG_PATH.exists()
    with LOG_PATH.open("a", newline="") as f:
        writer = csv.writer(f)
        if new:
            writer.writerow(["experiment", "count", "h_min_mm", "angles_deg"])
        writer.writerow([letter, len(objects), fo.H_MIN, " ".join(f"{o['angle']:.1f}" for o in objects)])
    print(f"저장: captures/live_{letter}.png  실험 {letter}, 물체 {len(objects)}개, H_MIN={fo.H_MIN:.0f} mm")


def main() -> None:
    for name in ("3_find_objects.py", "4_live_find.py"):
        if "_" * 4 in (Path(__file__).parent / name).read_text(encoding="utf-8"):
            raise SystemExit(f"{name}에 빈칸이 남았습니다. 3_find_objects.py의 빈칸 1, 2와 4_live_find.py의 빈칸 1, 2를 모두 채운 뒤 다시 실행하세요.")
    floor = cv2.imread(FLOOR_PATH, cv2.IMREAD_UNCHANGED)
    if floor is None:
        raise SystemExit("captures/floor_depth.tiff가 없습니다. code/D2 폴더(cd code/D2)에서 실행했는지 보고, 1_capture_pair.py를 먼저 실행하세요.")
    camera = Camera()
    if not find_and_connect(camera):
        return
    nums = [int(p.stem[5:]) for p in Path("captures").glob("live_[0-9][0-9][0-9].png")]
    saved = max(nums, default=-1) + 1  # 다시 실행해도 앞에서 저장한 화면을 덮어쓰지 않는다
    cv2.namedWindow("live", cv2.WINDOW_NORMAL)
    s = min(1000 / floor.shape[1], 640 / floor.shape[0])  # 창이 작게 뜨지 않게 화면에 맞춰 키운다
    cv2.resizeWindow("live", int(floor.shape[1] * s), int(floor.shape[0] * s))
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
            if key != -1 and chr(key & 0xFF) in EXPERIMENT_KEYS:
                log_experiment(chr(key & 0xFF), view, objects)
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
