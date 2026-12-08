"""D8 t13 — 작업 범위 검사는 낮은 값 이상, 높은 값 이하일 때 통과다.

실행: python t13_range_check.py
"""

LOW, HIGH = -350.0, 350.0  # 작업 범위 Y (mm)
print("작업 범위 Y:", LOW, "~", HIGH, "mm")
stopped = []

for y in (-400.0, -350.0, 0.0, 350.0, 350.1):
    # TODO(빈칸): y가 LOW 이상이고 HIGH 이하이면 True. 비교를 한 줄로 이어 쓴다.
    inside = ____
    print(f"Y {y:6.1f} mm: {'안' if inside else '밖 → 멈춤'}")
    if not inside:
        stopped.append(y)
print("멈추는 값:", stopped)
