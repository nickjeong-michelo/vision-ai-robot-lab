"""D2 t09 — 마스크에서 흰 덩어리마다 바깥 윤곽을 찾는다.

실행: python t09_contours.py
"""

import cv2
import numpy as np

mask = np.zeros((100, 100), np.uint8)
cv2.rectangle(mask, (10, 10), (39, 29), 255, -1)  # 30 × 20 px
cv2.rectangle(mask, (60, 50), (89, 89), 255, -1)  # 30 × 40 px
cv2.rectangle(mask, (10, 80), (14, 84), 255, -1)  # 5 × 5 px

# TODO(빈칸): 바깥 윤곽만(RETR_EXTERNAL), 꼭짓점만 남겨(CHAIN_APPROX_SIMPLE) 찾는다.
contours, _ = ____
print("덩어리 수:", len(contours))
for c in contours:
    print("면적:", cv2.contourArea(c))  # 윤곽선이 둘러싼 넓이라 픽셀 수보다 조금 작다
