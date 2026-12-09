"""D2 t08 — 열기 연산으로 커널보다 작은 흰 점을 지운다.

실행: python t08_open.py
"""

import cv2
import numpy as np

mask = np.zeros((12, 12), np.uint8)
mask[2:8, 2:9] = 255  # 물체 6 × 7칸
mask[10, 10] = 255  # 튄 점 1칸
kernel = np.ones((3, 3), np.uint8)

# TODO(빈칸): cv2.morphologyEx 함수로 열기 연산(cv2.MORPH_OPEN)을 한다.
opened = ____
print("열기 전 흰 칸:", int((mask > 0).sum()))
print("열기 후 흰 칸:", int((opened > 0).sum()))
print("튄 점 자리:", mask[10, 10], "→", opened[10, 10])
