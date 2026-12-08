"""D7 t14 — 작업 범위는 X, Y, Z 범위로 정한 상자다. 가장자리 자리는 범위 안쪽 끝에 가까워도 안이어야 한다. robot_io.check_pose의 작업 범위 검사와 같은 비교다. 로봇은 움직이지 않는다.

실행: python t14_workspace_edge.py
"""

X_RANGE = (250.0, 750.0)  # robot.json workspace_mm.x (연습 값, mm)
Y_RANGE = (-350.0, 350.0)  # robot.json workspace_mm.y (연습 값, mm)
spots = {
    "가운데": (500.0, 0.0),
    "가장자리": (500.0, 340.0),
    "조금 벗어남": (500.0, 360.0),
    "뒤쪽으로 벗어남": (760.0, 0.0),
}

for name, (x, y) in spots.items():
    # TODO(빈칸): X와 Y가 둘 다 범위 안(양 끝 포함)이면 True인 식을 쓴다.
    inside = ____
    print(f"{name}: X {x:.0f}  Y {y:.0f} mm →", "범위 안" if inside else "범위 밖, 검사에서 걸린다")
