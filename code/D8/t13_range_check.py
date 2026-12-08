"""D8 t13 — 작업 범위 검사는 낮은 값보다 작거나 높은 값보다 크면 멈춘다.

실행: python t13_range_check.py
"""

LOW, HIGH = -350.0, 350.0  # 작업 범위 Y (mm)
print("작업 범위 Y:", LOW, "~", HIGH, "mm")
stopped = []

for y in (-400.0, -350.0, 0.0, 350.0, 350.1):
    # TODO(빈칸): y가 LOW보다 작거나 HIGH보다 크면 True인 조건을 쓴다. 경계값은 범위 안이다.
    if ____:
        print(f"Y {y:6.1f} mm: 밖 → 멈춤")
        stopped.append(y)
    else:
        print(f"Y {y:6.1f} mm: 안")
print("멈추는 값:", stopped)
