"""D8 t03 — 경유점 번호마다 부를 gripper 메서드를 사전에 담는다.

실행: python t03_do_steps.py  (code/D8 폴더에서)
"""

from gripper_io import FakeGripper

gripper = FakeGripper()
GRIP_AT, RELEASE_AT = 2, 5

# TODO(빈칸): RELEASE_AT에 도착하면 부를 메서드 이름. gripper.grip과 짝이고, 이름은 gripper_io.py에 있다.
do_steps = {GRIP_AT: (gripper.grip, True), RELEASE_AT: (gripper.____, False)}  # 부를 메서드, 부른 뒤 DO 상태
for n, (switch, after) in do_steps.items():
    print(f"{n}번 도착 → 부른 뒤 DO 상태 {after}")
    switch()
