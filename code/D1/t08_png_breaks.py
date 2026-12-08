"""D1 t08 — 깊이를 8비트 영상(PNG)으로 저장하면 mm 값이 깨진다.

실행: python t08_png_breaks.py
결과: captures/t08.png
"""

from pathlib import Path

import cv2
import numpy as np

depth = np.array([[100.0, 255.0, 412.3, 520.8]], dtype=np.float32)
Path("captures").mkdir(exist_ok=True)
cv2.imwrite("captures/t08.png", depth.astype(np.uint8))  # 8비트(0~255)로 바꿔 저장
back = cv2.imread("captures/t08.png", cv2.IMREAD_UNCHANGED)
print("저장 전:", depth)

# TODO(빈칸): 다시 읽은 배열의 자료형(dtype)을 출력한다.
print("다시 읽은 자료형:", ____)
print("다시 읽은 값:", back)
print("차이 (mm):", depth - back)  # 255를 넘는 값은 크게 틀린다
