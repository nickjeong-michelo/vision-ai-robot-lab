"""D2 t04 — 바닥과 지금 depth를 둘 다 잰 픽셀만 뺄 수 있다.

실행: python t04_valid.py
"""

import numpy as np

floor = np.array([[600.0, np.nan, 600.0],
                  [600.0, 600.0, 0.0]], dtype=np.float32)  # 0도 못 잰 값으로 본다
depth = np.array([[600.0, 580.0, np.nan],
                  [575.0, 600.0, 580.0]], dtype=np.float32)

floor_ok = np.isfinite(floor) & (floor > 0)  # NaN도 아니고 0도 아닌 칸
# TODO(빈칸): 위 줄처럼 depth에서 쓸 수 있는 칸을 구한다.
depth_ok = ____
valid = floor_ok & depth_ok
print(valid)
