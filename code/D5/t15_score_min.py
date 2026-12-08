"""D5 t15 — SCORE_MIN보다 점수가 낮은 검출을 버린다. detector.py detect()의 keep 줄과 같다.

실행: python t15_score_min.py
"""

import numpy as np

# 검출 8개의 점수와 실제 물체인지(True) 아닌지(False). 놓인 물체는 6개다. 연습용 숫자다
scores = np.array([0.99, 0.98, 0.97, 0.91, 0.74, 0.62, 0.55, 0.31])
is_object = np.array([True, True, True, True, True, False, True, False])
REAL = 6

for SCORE_MIN in (0.5, 0.7, 0.9):
    # TODO(빈칸): 점수가 SCORE_MIN 이상인 검출만 True인 식을 쓴다.
    keep = ____
    found = int((keep & is_object).sum())
    print(f"SCORE_MIN {SCORE_MIN}: 정검출 {found}  미검출 {REAL - found}  오검출 {int((keep & ~is_object).sum())}")
