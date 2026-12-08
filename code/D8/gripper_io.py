"""D8 — 그리퍼 자리 DO 신호. 실습실 셀에는 그리퍼가 없어 로봇 컨트롤러의 DO 하나를 켜고 끄는 것으로 대신한다.

  grip()     DO 켬   (그리퍼가 있으면 닫기 = 물체를 잡는다)
  release()  DO 끔   (그리퍼가 있으면 열기 = 물체를 놓는다)
- FakeGripper: 연습 그리퍼. 화면에 출력만 한다
- RealGripper: 실습실 HCR-3A 컨트롤러 DO. 실제 API를 부르는 곳은 이 클래스 하나뿐이다 (강사가 채운다)
DO_NUMBER가 비어 있으면 실습실에서 실행하지 않는다.
"""

from typing import Protocol

DO_NUMBER: int | None = None  # 그리퍼 자리로 쓸 DO 번호. 펜던트 I/O 화면에서 확인한다 [확인 필요]
GRIP_WAIT_S = 0.5  # DO를 바꾼 뒤 다음 이동까지 기다리는 시간. 그리퍼가 있으면 다 닫히고 열리는 시간 [확인 필요]
API_TODO = "HCR-3A DO 호출 자리가 비어 있습니다. 강사에게 알려 주세요. [확인 필요]"


class Gripper(Protocol):
    def grip(self) -> None: ...
    def release(self) -> None: ...
    def disconnect(self) -> None: ...


class FakeGripper:
    """연습 그리퍼. 아무 신호도 바꾸지 않는다."""

    def grip(self) -> None:
        print("연습 그리퍼: DO 켬 (닫기)")

    def release(self) -> None:
        print("연습 그리퍼: DO 끔 (열기)")

    def disconnect(self) -> None:
        pass


class RealGripper:
    """실습실 HCR-3A 컨트롤러의 DO 하나. [확인 필요: 강사가 API에 맞춰 채운다]

    채울 때 지킬 것: grip, release는 DO를 바꾼 뒤 바로 돌아온다. 기다리는 시간은 1_pick_place.py가 GRIP_WAIT_S로 정한다.
    disconnect는 연결만 닫고 DO를 바꾸지 않는다. 1_pick_place.py는 이동 중 멈춘 뒤에도 finally에서 disconnect를 부른다.
    """

    def __init__(self, ip: str, do_number: int) -> None:
        raise NotImplementedError(API_TODO)

    def grip(self) -> None:
        raise NotImplementedError(API_TODO)

    def release(self) -> None:
        raise NotImplementedError(API_TODO)

    def disconnect(self) -> None:
        raise NotImplementedError(API_TODO)


def connect_gripper(real: bool, limits) -> Gripper:
    """real이 아니면 연습 그리퍼. 연습 robot.json이나 빈 DO_NUMBER로는 실습실 DO를 바꾸지 않는다."""
    if not real:
        print("연습 그리퍼로 실행합니다. 실습실 DO 신호는 바뀌지 않습니다.")
        return FakeGripper()
    if limits.practice:
        raise SystemExit("robot.json이 연습 파일입니다. 강사가 장비에서 확인한 robot.json으로 바꾸세요.")
    if DO_NUMBER is None:
        raise SystemExit("gripper_io.py의 DO_NUMBER가 비어 있습니다. 강사가 펜던트 I/O 화면에서 확인한 번호를 넣으세요.")
    return RealGripper(limits.ip, DO_NUMBER)
