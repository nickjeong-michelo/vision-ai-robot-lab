"""D2 t04 — 바닥과 지금 깊이를 둘 다 잰 픽셀만 뺄 수 있다.

실행: python t04_valid.py
"""

import numpy as np

floor = np.array([[600.0, np.nan, 600.0],
                  [600.0, 600.0, 0.0]], dtype=np.float32)  # 0도 못 잰 값으로 본다
depth = np.array([[600.0, 580.0, np.nan],
                  [575.0, 600.0, 580.0]], dtype=np.float32)

# TODO(빈칸): floor와 depth가 둘 다 NaN이 아닌 칸은 True인 식을 쓴다.
valid = ____ & (floor > 0) & (depth > 0)
print(valid)
