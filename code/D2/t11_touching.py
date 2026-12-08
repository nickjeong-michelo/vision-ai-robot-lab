"""D2 t11 — 맞붙은 물체 두 개는 덩어리 하나로 나온다.

실행: python t11_touching.py
"""

import cv2
import numpy as np

mask = np.zeros((60, 100), np.uint8)
cv2.rectangle(mask, (10, 10), (39, 49), 255, -1)
cv2.rectangle(mask, (40, 10), (69, 49), 255, -1)  # 바로 옆에 붙은 물체

contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
# TODO(빈칸): 찾은 덩어리 개수를 출력한다.
print("물체 2개를 붙이면:", ____)

mask[:, 40] = 0  # 사이에 1 px 틈
contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
print("1 px 틈을 두면:", len(contours))
