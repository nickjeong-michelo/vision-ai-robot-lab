"""D2 t14 — 물체 높이는 중심 한 점 대신 덩어리 안 중앙값으로 읽는다.

실행: python t14_region_median.py
"""

import cv2
import numpy as np

height = np.zeros((40, 60), np.float32)
height[10:30, 10:50] = 25.0  # 높이 25 mm 물체
height[18:23, 28:33] = 0.0  # 가운데 반짝여 못 잰 곳 (높이 0)

mask = (height > 5).astype(np.uint8) * 255
contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
region = np.zeros(mask.shape, np.uint8)
cv2.drawContours(region, contours, -1, 255, cv2.FILLED)  # 윤곽 안쪽을 모두 칠한다
inside = region > 0

print("중심 한 점:", height[20, 30])
# TODO(빈칸): 덩어리 안(inside) 높이의 중앙값
print("덩어리 안 중앙값:", ____)
