"""D7 t15 — SAFE_Z_MM은 작업대 위 가장 높은 물건보다 높고, robot.json 작업 범위 Z 위쪽 끝을 넘으면 안 된다. 조 설정 SAFE_Z_MM을 정할 때 쓰는 조건이다.

실행: python t15_safe_z_range.py
"""

Z_TOP_MM = 400.0  # robot.json workspace_mm.z 위쪽 끝 (연습 값, mm)
TALLEST_MM = 150.0  # 작업대 위 가장 높은 물건 높이. 연습용 예시 값이다. 우리 조는 직접 잰다

# 가장 높은 물건 높이는 조마다 다르다. 이 값은 연습용이다.
print(f"가장 높은 물건 {TALLEST_MM:.0f} mm, Z 위쪽 끝 {Z_TOP_MM:.0f} mm")
for safe_z in (120.0, 150.0, 200.0, 450.0):
    # TODO(빈칸): TALLEST_MM보다 높고 Z_TOP_MM 이하이면 True인 식을 쓴다.
    ok = ____
    print(f"SAFE_Z_MM {safe_z:.0f} mm:", "쓸 수 있다" if ok else "쓰지 못한다")
