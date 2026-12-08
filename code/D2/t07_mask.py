"""D2 t07 — 높이가 H_MIN보다 큰 칸만 흰색(255)으로 남긴다. 이것이 마스크다.

실행: python t07_mask.py
"""

import numpy as np

height = np.array([[0.3, 0.8, 0.2, 0.1, 0.4],
                   [0.5, 25.1, 24.8, 0.2, 7.2],  # 7.2: 튄 점
                   [0.1, 24.9, 25.2, 0.6, 0.3]], dtype=np.float32)
H_MIN = 5.0  # mm

# TODO(빈칸): 높이가 H_MIN보다 큰 칸은 True인 식을 쓴다.
mask = (____).astype(np.uint8) * 255
print(mask)
print("흰 칸:", int((mask > 0).sum()))
