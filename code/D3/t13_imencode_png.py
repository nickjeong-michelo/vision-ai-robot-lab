"""D3 t13 — 그림을 png 바이트 배열로 바꾼다. 4_review_labels.py가 review/1_상자.png를 저장하기 전에 하는 일이다.

실행: python t13_imencode_png.py
"""

import cv2
import numpy as np

img = np.full((20, 30, 3), 255, np.uint8)
# TODO(빈칸): 그림을 png 바이트 배열로 바꾼다. cv2.imencode(확장자, 그림)은 (성공 여부, 배열) 두 값을 돌려준다. 확장자는 ".png"이고, 이 줄에 필요한 것은 그중 배열이다.
png = ____
print("배열 종류:", png.dtype, "길이가 0보다 큼:", len(png) > 0)
print("맨 앞 4바이트:", png[:4].tolist())
