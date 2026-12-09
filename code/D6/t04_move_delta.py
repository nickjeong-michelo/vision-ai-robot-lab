"""D6 t04 — 물체를 옮기기 전후의 베이스 좌표 차이로 축 방향을 검산한다. 실습 2의 +X, +Y 50 mm 검산과 같다.

실행: python t04_move_delta.py
"""

import numpy as np

before = np.array([535.5, 98.0])  # 옮기기 전 베이스 X, Y (mm)
cases = {  # 물체를 +X로 50 mm 옮긴 뒤의 값
    "방향이 맞음": [585.4, 98.2],
    "X 방향이 반대": [485.6, 98.1],
    "X와 Y가 바뀜": [535.7, 148.0],
}
for name, after in cases.items():
    # TODO(빈칸): 옮긴 뒤 값에서 옮기기 전 값을 뺀다. after는 리스트이고 before는 배열이니 np.array()로 배열로 바꿔서 뺀다.
    delta = ____
    print(f"{name}: ΔX {delta[0]:+.1f}  ΔY {delta[1]:+.1f}")
