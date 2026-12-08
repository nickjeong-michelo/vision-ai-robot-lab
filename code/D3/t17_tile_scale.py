"""D3 t17 — 덩어리를 정해진 칸 크기에 맞추는 배율을 구한다. 4_review_labels.py의 tile()이다.

실행: python t17_tile_scale.py
"""

import cv2
import numpy as np

TILE = 160  # px. 칸 한 개의 크기

for shape in [(60, 90), (200, 120)]:  # 덩어리 크기 (높이, 너비)
    # TODO(빈칸): 긴 변이 TILE - 8이 되는 배율. 줄일 길이(TILE - 8)를 지금 긴 변 max(shape)로 나눈다.
    scale = ____
    img = cv2.resize(np.zeros((*shape, 3), np.uint8), None, fx=scale, fy=scale)
    cell = np.full((TILE + 24, TILE, 3), 255, np.uint8)  # 아래 24 px은 파일 이름 자리
    cell[4 : 4 + img.shape[0], 4 : 4 + img.shape[1]] = img
    print(shape, "→", img.shape[:2], "칸:", cell.shape[:2])
