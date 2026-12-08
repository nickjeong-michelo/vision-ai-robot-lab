"""D1 t16 — 장마다 못 잰 픽셀의 비율을 구한다.

실행: python t16_valid_ratio.py
"""

import numpy as np

stack = np.array([
    [[500.0, np.nan], [400.0, 410.0]],
    [[500.4, np.nan], [np.nan, np.nan]],
    [[499.8, 601.0], [400.1, 409.0]],
], dtype=np.float32)  # 3장, 2×2 픽셀

# TODO(빈칸): 장 번호 축(0)은 남기고, 세로·가로 두 축으로 평균을 낸다.
ratio = np.isnan(stack).mean(axis=____)
for i, r in enumerate(ratio):
    print(f"{i}번 장: 못 잰 픽셀 {r:.0%}")  # 25%, 75%, 0%
