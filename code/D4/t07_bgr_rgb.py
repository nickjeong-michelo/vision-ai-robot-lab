"""D4 t07 — OpenCV 컬러(BGR, 세로×가로×3)를 모델 입력 모양(RGB, 3×세로×가로)으로 바꾼다. detector.py의 to_tensor()와 같은 줄.

실행: python t07_bgr_rgb.py
"""

import numpy as np

color = np.zeros((2, 3, 3), np.uint8)
color[:, :, 0] = 200  # OpenCV는 파랑(B), 초록(G), 빨강(R) 순서
color[:, :, 2] = 40

# TODO(빈칸): 채널 순서를 뒤집고(BGR -> RGB) 세로×가로×3을 3×세로×가로로 바꾼다.
rgb = ____
print("모양:", color.shape, "->", rgb.shape)
print("첫 채널(빨강) 값:", rgb[0, 0, 0])
print("0~1로 바꾼 최댓값:", round(float((rgb / 255).max()), 2))
