"""D4 t03 — 마스크를 감싸는 상자 [x0, y0, x1, y1]를 구한다. photo_dataset.py의 mask_box()와 같은 줄.

실행: python t03_mask_box.py
"""

import numpy as np

mask = np.zeros((8, 10), np.uint8)
mask[2:5, 3:8] = 1
mask[2:4, 6:8] = 0  # ㄴ자 모양

ys, xs = np.nonzero(mask)
# TODO(빈칸): [x0, y0, x1, y1]. x1, y1은 가장 큰 칸 번호 + 1이다 (끝은 포함하지 않는다). 값마다 float()로 감싼다(numpy 2에서 np.int64(3)이 아니라 3.0으로 찍힌다).
box = [____]
print("상자:", box)
print("상자 넓이:", int((box[2] - box[0]) * (box[3] - box[1])), " 마스크 칸 수:", int(mask.sum()))
