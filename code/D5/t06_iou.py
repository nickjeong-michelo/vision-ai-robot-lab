"""D5 t06 — 두 마스크가 겹친 정도(IoU)를 구한다. 3_check_with_depth.py가 모델 물체와 depth 덩어리를 짝지을 때 쓴다.

실행: python t06_iou.py
"""

import numpy as np


def iou(a, b):
    union = np.logical_or(a, b).sum()
    # TODO(빈칸): 두 마스크가 모두 True인 칸 수. np.logical_and를 쓴다.
    inter = ____
    return float(inter / union) if union else 0.0


a = np.zeros((60, 60), bool)
a[10:30, 10:30] = True  # 20 × 20
b = np.zeros((60, 60), bool)
b[20:40, 10:30] = True  # a를 10 px 아래로 민 것
c = np.zeros((60, 60), bool)
c[11:31, 10:30] = True  # a를 1 px 아래로 민 것

for name, other in (("b", b), ("c", c)):
    score = iou(a, other)
    print(f"a와 {name}: IoU {score:.2f} →", "같은 물체" if score > 0.5 else "다른 물체")
