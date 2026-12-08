"""D7 t03 — 물체와 놓을 곳의 수평 거리(X, Y만)가 SAME_SPOT_MM보다 가까우면 같은 자리로 보고 멈춘다. 2_move_path.py main()의 검사다.

실행: python t03_same_spot.py
"""

SAME_SPOT_MM = 50.0
object_xy = (535.5, 98.0)  # 물체 X, Y (mm)
places = {"연습 놓을 곳": (400.0, -250.0), "물체를 그대로 둔 자리": (520.0, 110.0), "옆 자리": (590.0, 98.0)}

for name, xy in places.items():
    # TODO(빈칸): 물체와 놓을 곳 사이 수평 거리(mm) = (X 차이² + Y 차이²)의 제곱근(** 0.5). Z는 넣지 않는다.
    gap = ____
    print(f"{name}: {gap:.1f} mm →", "같은 자리, 멈춘다" if gap < SAME_SPOT_MM else "통과")
