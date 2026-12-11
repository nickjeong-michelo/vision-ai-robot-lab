"""D1 5_capture_series — 같은 장면을 정한 장 수만큼 이어서 찍어 폴더 하나에 저장한다.

실행: python 5_capture_series.py 5 exp_a   (5장을 captures/exp_a 폴더에 저장)
결과: captures/exp_a/color_000.png, depth_000.tiff, ..., depth_004.tiff, series.json(장 수, 찍을 때 3D 노출 시간 목록과 표면 평활화 값)
- 찍는 동안 카메라와 물체를 건드리지 않는다.
- 같은 폴더 이름으로 다시 실행하면 그 폴더에 앞서 찍은 color_*.png, depth_*.tiff를 지우고 새로 찍는다.
- 빈칸 1은 t15_argv.py, 빈칸 2는 t19_exposure_read.py와 같은 내용이다. 표면 평활화 값은 t20_smoothing_read.py와 같은 방법으로 읽는다.
"""

import json
import sys
from pathlib import Path

import cv2
from mecheye.area_scan_3d_camera import (
    Camera,
    Frame2DAnd3D,
    PointCloudSurfaceSmoothing,
    Scanning3DExposureSequence,
)
from mecheye.area_scan_3d_camera_utils import find_and_connect
from mecheye.shared import show_error

if "_" * 4 in Path(__file__).read_text(encoding="utf-8"):
    raise SystemExit("빈칸을 먼저 채우세요. 어느 t파일과 같은 줄인지는 이 파일 맨 위 설명에 있습니다.")


def read_exposure(camera):
    """지금 3D 노출 시간 목록(ms) 리스트를 읽는다. 못 읽으면 None. t19_exposure_read.py와 같은 방법이다."""
    # TODO(빈칸 2): 3D 노출 시간 목록의 파라미터 이름. t19_exposure_read.py와 같다.
    error, sequence = camera.current_user_set().get_float_array_value(____)
    if not error.is_ok():
        show_error(error)
        return None
    return list(sequence)


def read_smoothing(camera):
    """지금 표면 평활화 값을 Off, Weak, Normal, Strong 중 글자로 읽는다. 못 읽으면 None. t20_smoothing_read.py와 같은 방법이다."""
    error, value = camera.current_user_set().get_enum_value(PointCloudSurfaceSmoothing.name)
    if not error.is_ok():
        show_error(error)
        return None
    words = {
        PointCloudSurfaceSmoothing.Value_Off: "Off",
        PointCloudSurfaceSmoothing.Value_Weak: "Weak",
        PointCloudSurfaceSmoothing.Value_Normal: "Normal",
        PointCloudSurfaceSmoothing.Value_Strong: "Strong",
    }
    return words.get(value, str(value))


def main() -> None:
    if len(sys.argv) < 3:
        raise SystemExit("장 수와 폴더 이름을 적어 주세요. 예: python 5_capture_series.py 5 exp_a")
    # TODO(빈칸 1): 첫 번째 인자(장 수)를 정수로 바꾼다.
    count = ____
    save_dir = Path("captures") / sys.argv[2]
    save_dir.mkdir(parents=True, exist_ok=True)

    camera = Camera()
    if not find_and_connect(camera):
        return
    try:
        old = [*save_dir.glob("color_*.png"), *save_dir.glob("depth_*.tiff")]
        for f in old:  # 남겨 두면 6_jitter_map.py가 새 장과 함께 읽는다
            f.unlink()
        if old:
            print(f"앞서 찍은 파일 {len(old)}개를 지웠습니다: {save_dir}")
        for i in range(count):
            frame = Frame2DAnd3D()
            status = camera.capture_2d_and_3d(frame)
            if not status.is_ok():
                show_error(status)
                return
            cv2.imwrite(str(save_dir / f"color_{i:03d}.png"), frame.frame_2d().get_color_image().data())
            cv2.imwrite(str(save_dir / f"depth_{i:03d}.tiff"), frame.frame_3d().get_depth_map().data())
            print(f"{i + 1}/{count} 저장")
        exposure = read_exposure(camera)
        smoothing = read_smoothing(camera)
    finally:
        camera.disconnect()
    series = {"count": count, "exposure_ms": exposure, "surface_smoothing": smoothing}
    (save_dir / "series.json").write_text(json.dumps(series), encoding="utf-8")
    print("3D 노출 시간 목록 (ms):", exposure)
    print("표면 평활화 (Surface Smoothing):", smoothing)
    print("저장:", save_dir.resolve())


if __name__ == "__main__":
    main()
