"""D6~D8 공용 — 로봇 이동 앞의 안전 검사와 로봇 연결. D7, D8도 이 파일을 그대로 쓴다.

모든 이동은 move_to() 한 곳을 거친다. 아래 5가지 중 하나라도 걸리면 움직이지 않고 SafetyError로 멈춘다.
  1. 비상정지가 풀려 있는가 (이동 중에도 계속 본다)
  2. 목표 Z가 안전 높이 하한(z_min_mm) 이상인가
  3. 목표 X, Y, Z가 작업 범위(workspace_mm) 안인가
  4. 속도가 0보다 크고 상한(speed_max_mm_s) 이하인가
  5. 제한 시간(timeout_s) 안에 도착하는가. 넘으면 로봇을 세운다
안전값은 robot.json에서 읽는다. 값이 하나라도 비어 있으면 움직이지 않는다.
- FakeRobot: 연습 로봇. 이동 명령을 화면에 출력만 하고 바로 도착한 것으로 본다
- RealRobot: 실습실 HCR-3A. 실제 로봇 API를 부르는 곳은 이 클래스 하나뿐이다 (강사가 채운다)
연습 robot.json(0_make_sample.py가 만든 것, "practice": true)으로는 RealRobot에 연결하지 않는다.
"""

import json
import socket
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

ROBOT_PATH = Path("robot.json")
POLL_S = 0.05  # 도착·비상정지를 확인하는 간격
API_TODO = "HCR-3A API 호출 자리가 비어 있습니다. 강사에게 알려 주세요."
STATUS_PORT = 8001  # HCR 컨트롤러가 상태를 JSON으로 계속 보내는 포트. 이 파일은 받기만 하고 아무것도 보내지 않는다
STATUS_SEP = b"\x0c"  # 메시지 사이 구분 문자
STATUS_STALE_S = 1.0  # 이 시간 동안 새 상태가 없으면 연결이 끊긴 것으로 본다 (정상일 때 초당 약 11번 온다)
# 아래 값일 때만 움직여도 된다고 본다. 서보 OFF·대기 상태에서 본 값이다. 그 밖의 값은 모두 멈춤으로 본다
SAFE_OPERATION = {
    "emergencyButtonStatus": "EMER_BUTTON_RELEASED",
    "emergencySWStatus": "EMER_BUTTON_RELEASED",
    "isCollision": False,
    "safeguardEvent": "RESUME",
    "malfunctionEvent": "NORMAL",
}


class SafetyError(Exception):
    """안전 검사에 걸려 움직이지 않았거나, 이동 중 멈췄다."""


@dataclass(frozen=True)
class Limits:
    practice: bool
    ip: str | None
    z_min_mm: float
    workspace_mm: tuple[tuple[float, float], tuple[float, float], tuple[float, float]]  # X, Y, Z (최소, 최대)
    speed_max_mm_s: float
    timeout_s: float
    tool_rotation_deg: tuple[float, float, float]  # 끝단이 아래를 보는 자세. 뜻은 RealRobot이 정한다


@dataclass(frozen=True)
class Pose:
    x_mm: float
    y_mm: float
    z_mm: float
    rotation_deg: tuple[float, float, float]


class Robot(Protocol):
    def estop_released(self) -> bool: ...
    def start_move(self, pose: Pose, speed_mm_s: float) -> None: ...
    def arrived(self) -> bool: ...
    def stop(self) -> None: ...
    def close(self) -> None: ...


def _number(data: dict, key: str) -> float:
    value = data.get(key)
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        raise SystemExit(f"robot.json의 {key}가 비어 있거나 숫자가 아닙니다. 장비에서 확인한 값을 채우세요.")
    return float(value)


def load_limits(path: Path = ROBOT_PATH) -> Limits:
    """robot.json을 읽는다. 없거나 값이 비어 있으면 멈춘다."""
    if not path.exists():
        raise SystemExit("robot.json이 없습니다. 연습이면 0_make_sample.py를 실행하고, 실습실 로봇이면 강사의 파일을 받으세요.")
    data = json.loads(path.read_text(encoding="utf-8"))
    box = data.get("workspace_mm") or {}
    workspace = []
    for axis in ("x", "y", "z"):
        pair = box.get(axis)
        if not (isinstance(pair, list) and len(pair) == 2 and all(isinstance(a, (int, float)) for a in pair)):
            raise SystemExit(f"robot.json의 workspace_mm.{axis}가 비어 있습니다. [최소, 최대] mm를 채우세요.")
        if pair[0] >= pair[1]:
            raise SystemExit(f"robot.json의 workspace_mm.{axis}는 [최소, 최대] 순서여야 합니다: {pair}")
        workspace.append((float(pair[0]), float(pair[1])))
    rotation = data.get("tool_rotation_deg")
    if not (isinstance(rotation, list) and len(rotation) == 3 and all(isinstance(a, (int, float)) for a in rotation)):
        raise SystemExit("robot.json의 tool_rotation_deg가 비어 있습니다. 끝단이 아래를 보는 자세 [rx, ry, rz]를 채우세요.")
    limits = Limits(
        practice=data.get("practice") is True,
        ip=data.get("ip"),
        z_min_mm=_number(data, "z_min_mm"),
        workspace_mm=(workspace[0], workspace[1], workspace[2]),
        speed_max_mm_s=_number(data, "speed_max_mm_s"),
        timeout_s=_number(data, "timeout_s"),
        tool_rotation_deg=(float(rotation[0]), float(rotation[1]), float(rotation[2])),
    )
    if limits.speed_max_mm_s <= 0 or limits.timeout_s <= 0:
        raise SystemExit("robot.json의 speed_max_mm_s와 timeout_s는 0보다 커야 합니다.")
    return limits


def check_pose(limits: Limits, pose: Pose, speed_mm_s: float) -> None:
    """검사 2~4. 걸리면 SafetyError. 숫자가 아닌 값(nan)도 작업 범위 검사에서 걸린다."""
    if pose.z_mm < limits.z_min_mm:
        raise SafetyError(f"Z {pose.z_mm:.1f} mm가 안전 높이 하한 {limits.z_min_mm:.0f} mm보다 낮습니다.")
    for axis, value, (low, high) in zip("XYZ", (pose.x_mm, pose.y_mm, pose.z_mm), limits.workspace_mm):
        if not low <= value <= high:
            raise SafetyError(f"{axis} {value:.1f} mm가 작업 범위 {low:.0f}~{high:.0f} mm 밖입니다.")
    if not 0 < speed_mm_s <= limits.speed_max_mm_s:
        raise SafetyError(f"속도 {speed_mm_s:.0f} mm/s가 0보다 크고 상한 {limits.speed_max_mm_s:.0f} mm/s 이하여야 합니다.")


def move_to(robot: Robot, limits: Limits, pose: Pose, speed_mm_s: float) -> None:
    """안전 검사 5가지를 통과하면 pose로 직선 이동하고 도착을 기다린다."""
    if not robot.estop_released():
        raise SafetyError("비상정지가 눌려 있습니다. 주변을 확인하고 해제한 뒤 다시 실행하세요.")
    check_pose(limits, pose, speed_mm_s)
    robot.start_move(pose, speed_mm_s)
    deadline = time.monotonic() + limits.timeout_s
    while not robot.arrived():
        if not robot.estop_released():
            raise SafetyError("이동 중 비상정지가 눌렸습니다.")
        if time.monotonic() > deadline:
            robot.stop()
            raise SafetyError(f"{limits.timeout_s:.0f} s 안에 도착하지 않아 로봇을 세웠습니다.")
        time.sleep(POLL_S)


class FakeRobot:
    """연습 로봇. 로봇 없이 끝까지 돌려 보는 용도다. 아무것도 움직이지 않는다."""

    def estop_released(self) -> bool:
        return True

    def start_move(self, pose: Pose, speed_mm_s: float) -> None:
        r = ", ".join(f"{a:.0f}" for a in pose.rotation_deg)
        print(f"연습 로봇: 직선 이동 X {pose.x_mm:.1f}  Y {pose.y_mm:.1f}  Z {pose.z_mm:.1f} mm  자세 ({r})°  속도 {speed_mm_s:.0f} mm/s")

    def arrived(self) -> bool:
        return True

    def stop(self) -> None:
        print("연습 로봇: 정지")

    def close(self) -> None:
        pass


class RealRobot:
    """실습실 HCR-3A. 실제 로봇 API를 부르는 곳은 이 클래스뿐이다. 강사가 API에 맞춰 채운다.

    채울 때 지킬 것: start_move는 명령만 보내고 바로 돌아온다(도착을 기다리지 않는다).
    도착 판정과 제한 시간은 move_to가 arrived()를 불러 직접 본다. 좌표 단위는 mm, 각도는 °다.
    상태 읽기(비상정지·충돌·현재 위치)는 STATUS_PORT에서 받기만 한다. 이동·정지 명령은 아직 비어 있다.
    """

    def __init__(self, ip: str) -> None:
        self._sock = socket.create_connection((ip, STATUS_PORT), timeout=3)
        self._sock.settimeout(STATUS_STALE_S)
        self._latest = {}  # 주제 이름 -> (받은 시각, data)
        self._lock = threading.Lock()
        self._closed = False
        self._error = ""
        self._thread = threading.Thread(target=self._read_loop, daemon=True)
        self._thread.start()

    def _read_loop(self) -> None:
        buffer = b""
        while not self._closed:
            try:
                chunk = self._sock.recv(65536)
            except socket.timeout:
                continue  # 받은 시각으로 끊김을 판정한다
            except OSError as e:
                self._error = str(e)
                return
            if not chunk:
                self._error = "컨트롤러가 연결을 끊었습니다"
                return
            buffer += chunk
            *messages, buffer = buffer.split(STATUS_SEP)  # 마지막 조각은 아직 덜 온 메시지일 수 있다
            for raw in messages:
                self._store(raw)

    def _store(self, raw: bytes) -> None:
        try:
            message = json.loads(raw)
            topic = message["type"]
            data = message["data"]["data"].get("data")
        except (ValueError, KeyError, TypeError, AttributeError):
            return  # 모르는 모양의 메시지는 버린다
        with self._lock:
            self._latest[topic] = (time.monotonic(), data)

    def status(self, topic: str):
        """topic의 가장 최근 data. 최근 STATUS_STALE_S 안에 받은 것이 없으면 SafetyError."""
        with self._lock:
            item = self._latest.get(topic)
        if item is None or time.monotonic() - item[0] > STATUS_STALE_S:
            reason = self._error or f"{STATUS_STALE_S:.0f} s 넘게 새 상태가 오지 않았습니다"
            raise SafetyError(f"로봇 상태({topic})를 읽지 못했습니다: {reason}")
        return item[1]

    def wait_ready(self, timeout_s: float = 3.0) -> None:
        """연결 직후 첫 상태가 들어올 때까지 기다린다."""
        deadline = time.monotonic() + timeout_s
        while True:
            try:
                self.status("status/operation")
                return
            except SafetyError:
                if time.monotonic() > deadline:
                    raise
                time.sleep(POLL_S)

    def estop_released(self) -> bool:
        """비상정지 버튼·스위치가 풀려 있고 충돌·안전 정지·고장이 없을 때만 True."""
        operation = self.status("status/operation")
        return all(operation.get(key) == value for key, value in SAFE_OPERATION.items())

    def tool_pose(self) -> Pose:
        """현재 공구 끝 위치(mm)와 자세(rx, ry, rz °)."""
        p = self.status("motion/tool/position")
        return Pose(p["x"], p["y"], p["z"], (p["rx"], p["ry"], p["rz"]))

    def joints_deg(self) -> dict:
        """현재 관절 각도(°). base, shoulder, elbow, wrist1, wrist2, wrist3."""
        return dict(self.status("motion/joint/position"))

    def start_move(self, pose: Pose, speed_mm_s: float) -> None:
        raise NotImplementedError(API_TODO)

    def arrived(self) -> bool:
        raise NotImplementedError(API_TODO)

    def stop(self) -> None:
        raise NotImplementedError(API_TODO)

    def close(self) -> None:
        self._closed = True
        self._sock.close()


def connect(real: bool, limits: Limits) -> Robot:
    """real이 아니면 연습 로봇. 연습 robot.json으로는 실습실 로봇에 연결하지 않는다."""
    if not real:
        print("연습 로봇으로 실행합니다. 실습실 로봇은 움직이지 않습니다.")
        return FakeRobot()
    if limits.practice:
        raise SystemExit("robot.json이 연습 파일입니다. 강사가 장비에서 확인한 robot.json으로 바꾸세요.")
    if not limits.ip:
        raise SystemExit("robot.json의 ip가 비어 있습니다.")
    robot = RealRobot(limits.ip)
    robot.wait_ready()
    return robot


if __name__ == "__main__":
    # 강사용 연결 확인: python robot_io.py 192.168.3.88  (받기만 한다. 로봇은 움직이지 않는다)
    import sys

    robot = RealRobot(sys.argv[1])
    try:
        robot.wait_ready()
        operation = robot.status("status/operation")
        print("상태:", operation.get("operationStatus"), operation.get("robotState"))
        print("움직여도 되는 상태:", robot.estop_released())
        for key in SAFE_OPERATION:
            print(f"  {key}: {operation.get(key)}")
        pose = robot.tool_pose()
        print(f"공구 끝: X {pose.x_mm:.1f}  Y {pose.y_mm:.1f}  Z {pose.z_mm:.1f} mm  자세 {tuple(round(a, 1) for a in pose.rotation_deg)}°")
        print("관절:", {k: round(v, 1) for k, v in robot.joints_deg().items()})
    finally:
        robot.close()
