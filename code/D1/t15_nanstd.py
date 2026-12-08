"""D1 t15 — 같은 픽셀이 장마다 얼마나 흔들리는지 표준편차로 잰다.

실행: python t15_nanstd.py
"""

import numpy as np

stack = np.array([
    [[500.0, 600.0], [400.0, np.nan]],
    [[500.4, 603.0], [400.0, 455.0]],
    [[499.8, 597.5], [400.1, np.nan]],
], dtype=np.float32)  # 3장, 2×2 픽셀

# TODO(빈칸): 픽셀마다 장 방향(axis=0)으로 표준편차를 구한다. NaN은 뺀다.
jitter = ____
print("흔들림 (mm):")
print(np.round(jitter, 2))

count = np.isfinite(stack).sum(axis=0)
print("잰 장 수:")
print(count)  # 오른쪽 아래는 1장뿐이라 흔들림이 0으로 나온다. 흔들림이 없다는 뜻이 아니다
