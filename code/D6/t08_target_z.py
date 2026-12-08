"""D6 t08 — 끝단이 갈 Z는 물체 윗면 Z에 띄우는 높이를 더한 값이다. 3_move_above.py의 Pose 줄과 같다. 로봇은 없다.

실행: python t08_target_z.py
"""

base = {"name": "상자", "x_mm": 535.5, "y_mm": 98.0, "z_mm": 42.3}  # 연습 base_target.json
Z_MIN, Z_MAX = 30.0, 400.0  # mm. 연습 robot.json의 Z 작업 범위

for CLEARANCE_MM in (100.0, -20.0, 500.0):  # 3_move_above.py 맨 위 값
    # TODO(빈칸): 끝단 Z = 물체 윗면 Z(base["z_mm"]) + CLEARANCE_MM
    goal_z = ____
    print(f"띄움 {CLEARANCE_MM:.0f} mm → 끝단 Z {goal_z:.1f} mm (물체 윗면 {base['z_mm']} mm)")
    print("  작업 범위", "안" if Z_MIN <= goal_z <= Z_MAX else "밖", f"({Z_MIN:.0f}~{Z_MAX:.0f} mm)")
