"""D6~D8 공용 — 로봇 이동 앞의 안전 검사와 로봇 연결. D7, D8도 이 파일을 그대로 쓴다.

모든 이동은 move_to() 한 곳을 거친다. 아래 5가지 중 하나라도 걸리면 움직이지 않고 SafetyError로 멈춘다.
  1. 비상정지가 풀려 있는가 (이동 중에도 계속 본다)
  2. 목표 Z가 안전 높이 하한(z_min_mm) 이상인가
  3. 목표 X, Y, Z가 작업 범위(workspace_mm) 안인가
  4. 속도가 0보다 크고 상한(speed_max_mm_s) 이하인가
  5. 제한 시간(timeout_s) 안에 도착하는가. 넘으면 SafetyError로 멈춘다
     (실습실 로봇은 이동 중에 정지 명령을 받지 못한다. 이동 중 정지는 펜던트 비상정지로 한다)
안전값은 robot.json에서 읽는다. 값이 하나라도 비어 있으면 움직이지 않는다.
- FakeRobot: 연습 로봇. 이동 명령을 화면에 출력만 하고 바로 도착한 것으로 본다
- RealRobot: 실습실 HCR-3A. 실제 로봇 API를 부르는 곳은 이 클래스 하나뿐이다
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
BRIDGE_PORT = 12345  # 펜던트의 브리지 스크립트(RODI)가 이 PC의 이 포트로 접속한다
BRIDGE_WAIT_S = 60.0  # 브리지 스크립트 접속을 기다리는 시간
BRIDGE_REPLY_S = 3.0  # get_state 응답을 기다리는 시간
ACCEL_MM_S2 = 200.0  # moveLinear 최대 가속도 (RODI 기본값 1000 mm/s²보다 낮게)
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
        raise SystemExit(f"robot.json의 {key}가 비어 있거나 숫자가 아닙니다. 값을 추측해 넣지 말고 강사에게 실습실 robot.json을 받으세요(연습이면 python 0_make_sample.py).")
    return float(value)


def load_limits(path: Path = ROBOT_PATH) -> Limits:
    """robot.json을 읽는다. 없거나 값이 비어 있으면 멈춘다."""
    if not path.exists():
        raise SystemExit("robot.json이 없습니다. 연습이면 0_make_sample.py를 실행하고, 실습실 로봇이면 강사의 파일을 받으세요.")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        raise SystemExit(f"{path.as_posix()}이 깨져 있습니다. 파일을 지운 뒤 연습이면 python 0_make_sample.py를 다시 실행하고, 실습실이면 강사에게 robot.json을 다시 받으세요.") from None
    box = data.get("workspace_mm") or {}
    workspace = []
    for axis in ("x", "y", "z"):
        pair = box.get(axis)
        if not (isinstance(pair, list) and len(pair) == 2 and all(isinstance(a, (int, float)) for a in pair)):
            raise SystemExit(f"robot.json의 workspace_mm.{axis}가 비어 있습니다. 값을 추측해 넣지 말고 강사에게 실습실 robot.json을 받으세요(연습이면 python 0_make_sample.py).")
        if pair[0] >= pair[1]:
            raise SystemExit(f"robot.json의 workspace_mm.{axis}는 [최소, 최대] 순서여야 합니다: {pair}")
        workspace.append((float(pair[0]), float(pair[1])))
    rotation = data.get("tool_rotation_deg")
    if not (isinstance(rotation, list) and len(rotation) == 3 and all(isinstance(a, (int, float)) for a in rotation)):
        raise SystemExit("robot.json의 tool_rotation_deg가 비어 있습니다. 값을 추측해 넣지 말고 강사에게 실습실 robot.json을 받으세요(연습이면 python 0_make_sample.py).")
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
    """실습실 HCR-3A. 실제 로봇 API를 부르는 곳은 이 클래스뿐이다. 좌표 단위는 mm, 각도는 °다.

    상태 읽기(비상정지·충돌·현재 위치)는 컨트롤러 STATUS_PORT에서 받기만 한다.
    이동 명령은 펜던트에서 실행 중인 브리지 스크립트(강사 저장소 robot/hcr_bridge.script)로 보낸다.
    이 PC가 BRIDGE_PORT에서 기다리고, 스크립트가 접속해 JSON 한 줄씩 주고받는다.
    이 컨트롤러의 moveLinear는 끝날 때까지 돌아오지 않는다(opts.async_mode는 「this option is not
    supported」로 거부됨). 그래서 브리지는 이동 중 다음 명령을 읽지 못하고, stop()도 이동 중에는 듣지 않는다.
    이동 중 정지는 펜던트 비상정지로 한다.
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
        self._bridge = None
        self._bridge_buffer = b""
        self._next_id = 1
        self._moving_id = None
        try:
            self._connect_bridge(ip)
        except BaseException:
            self.close()
            raise

    def _connect_bridge(self, ip: str) -> None:
        """브리지 스크립트가 접속할 때까지 기다린다. 로봇 IP가 아닌 곳의 접속은 끊는다."""
        server = socket.create_server(("0.0.0.0", BRIDGE_PORT))
        deadline = time.monotonic() + BRIDGE_WAIT_S
        print(f"펜던트에서 브리지 스크립트를 실행하세요. 포트 {BRIDGE_PORT}에서 {BRIDGE_WAIT_S:.0f} s 기다립니다.")
        try:
            while self._bridge is None:
                server.settimeout(max(0.1, deadline - time.monotonic()))
                try:
                    conn, (peer, _) = server.accept()
                except TimeoutError:
                    raise SafetyError("브리지 스크립트가 접속하지 않았습니다. 펜던트에서 실행했는지, 스크립트의 PC_IP가 이 PC인지 확인하세요.") from None
                if peer != ip:
                    print(f"로봇이 아닌 곳({peer})의 접속을 끊었습니다.")
                    conn.close()
                    continue
                self._bridge = conn
        finally:
            server.close()
        # hello는 스크립트를 처음 실행할 때만 온다. 이미 돌던 스크립트가 다시 접속하면 오지 않으므로 get_state로 확인한다.
        request_id = self._bridge_send({"type": "get_state"})
        self._bridge_read(BRIDGE_REPLY_S, lambda m: m.get("type") == "state" and m.get("reply_to") == request_id)
        print("브리지 연결됨")

    def _bridge_send(self, message: dict) -> int:
        message_id = self._next_id
        self._next_id += 1
        self._bridge.sendall((json.dumps({"id": message_id, **message}) + "\n").encode())
        return message_id

    def _bridge_read(self, timeout_s: float, want) -> dict | None:
        """want(message)가 참인 메시지를 timeout_s 안에 받으면 돌려준다. 0이면 소켓을 한 번만 읽고 본다.
        브리지가 error를 보내면 SafetyError. timeout_s > 0인데 못 받으면 SafetyError."""
        deadline = time.monotonic() + timeout_s
        polled = False
        while True:
            while b"\n" in self._bridge_buffer:
                line, self._bridge_buffer = self._bridge_buffer.split(b"\n", 1)
                if not line.strip():
                    continue
                message = json.loads(line)
                if message.get("type") == "error":
                    raise SafetyError(f"브리지가 명령을 거부했습니다: {message.get('message')}")
                if want(message):
                    return message
            left = deadline - time.monotonic()
            if polled and left <= 0:
                if timeout_s > 0:
                    raise SafetyError(f"브리지 응답이 {timeout_s:.0f} s 안에 오지 않았습니다.")
                return None
            polled = True
            self._bridge.settimeout(min(max(left, 0.001), POLL_S))
            try:
                chunk = self._bridge.recv(65536)
            except TimeoutError:
                continue
            if not chunk:
                raise SafetyError("브리지 스크립트가 연결을 끊었습니다.")
            self._bridge_buffer += chunk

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

    def bridge_state(self) -> dict:
        """브리지 스크립트가 RODI로 읽은 상태(pose, flange_pose, joints). 이동 중에는 응답하지 않는다."""
        if self._moving_id is not None:
            raise SafetyError("이동 중에는 브리지 상태를 읽을 수 없습니다.")
        request_id = self._bridge_send({"type": "get_state"})
        return self._bridge_read(BRIDGE_REPLY_S, lambda m: m.get("type") == "state" and m.get("reply_to") == request_id)

    def start_move(self, pose: Pose, speed_mm_s: float) -> None:
        if self._moving_id is not None:
            raise SafetyError("앞 이동이 끝나지 않았습니다.")
        rx, ry, rz = pose.rotation_deg
        target = {"x": pose.x_mm, "y": pose.y_mm, "z": pose.z_mm, "rx": rx, "ry": ry, "rz": rz}
        self._moving_id = self._bridge_send(
            {"type": "move_linear", "pose_type": "tcp", "pose": target, "speed": speed_mm_s, "acceleration": ACCEL_MM_S2}
        )

    def arrived(self) -> bool:
        if self._moving_id is None:
            return True
        moving_id = self._moving_id
        done = self._bridge_read(0, lambda m: m.get("type") == "completed" and m.get("reply_to") == moving_id)
        if done is None:
            return False
        self._moving_id = None
        return True

    def stop(self) -> None:
        """정지 명령을 보낸다. 브리지는 지금 이동이 끝난 뒤에야 읽으므로 이동 중에는 듣지 않는다."""
        self._bridge_send({"type": "stop", "deceleration": 0.3})

    def close(self) -> None:
        self._closed = True
        if self._bridge is not None:
            self._bridge.close()
        self._sock.close()


def connect(real: bool, limits: Limits) -> Robot:
    """real이 아니면 연습 로봇. 연습 robot.json으로는 실습실 로봇에 연결하지 않는다."""
    if not real:
        print("연습 로봇으로 실행합니다. 실습실 로봇은 움직이지 않습니다.")
        return FakeRobot()
    if limits.practice:
        raise SystemExit("robot.json이 연습 파일입니다. 강사가 장비에서 확인한 robot.json으로 바꾸세요.")
    if not limits.ip:
        raise SystemExit("robot.json의 ip가 비어 있습니다. 강사에게 실습실 robot.json을 받으세요.")
    robot = RealRobot(limits.ip)
    robot.wait_ready()
    return robot


if __name__ == "__main__":
    # 강사용 연결 확인: python robot_io.py 192.168.3.88  (로봇은 움직이지 않는다)
    # 상태 포트를 받고, 브리지 스크립트가 접속하면 get_state만 보낸다. 이동 명령은 보내지 않는다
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
        print(f"공구 끝(상태 포트): X {pose.x_mm:.1f}  Y {pose.y_mm:.1f}  Z {pose.z_mm:.1f} mm  자세 {tuple(round(a, 1) for a in pose.rotation_deg)}°")
        print("관절(상태 포트):", {k: round(v, 1) for k, v in robot.joints_deg().items()})
        state = robot.bridge_state()
        print("공구 끝(브리지):", state.get("pose"))
        print("관절(브리지):", state.get("joints"))
    finally:
        robot.close()
