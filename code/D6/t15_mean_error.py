"""D6 t15 — 5회 ΔX, ΔY의 평균과 최대 거리를 구하고 부호가 모두 같은지 본다. 실습 5 기록표와 같다.

실행: python t15_mean_error.py
"""

import numpy as np

dx = np.array([4.8, 5.2, 4.1, 5.5, 4.6])  # 연습 값 (mm). 자로 잰 값이 아니다
dy = np.array([-0.4, 0.3, -0.2, 0.5, 0.1])

# TODO(빈칸): ΔX의 평균을 쓴다.
mean_dx = ____
mean_dy = dy.mean()
dist = np.sqrt(dx ** 2 + dy ** 2)
print(f"ΔX 평균 {mean_dx:+.1f} mm  ΔY 평균 {mean_dy:+.1f} mm  최대 거리 {dist.max():.1f} mm")
print("ΔX 부호:", "모두 같음" if (dx > 0).all() or (dx < 0).all() else "섞여 있음")
