"""D2 t04 — 빈 바닥의 높이가 0 근처에서 얼마나 달라지는지 보고 H_MIN 범위를 정한다.

실행: python t04_floor_noise.py
"""

import numpy as np

rng = np.random.default_rng(0)
height = rng.normal(0, 0.5, (100, 100)).astype(np.float32)  # 바닥: 0 mm 근처에서 흔들린다
height[40:60, 40:60] = 12.0  # 가장 낮은 물체 12 mm
floor_area = np.ones(height.shape, bool)
floor_area[40:60, 40:60] = False  # 물체 자리는 뺀다

ground = np.abs(height[floor_area])  # 바닥 칸 높이의 절댓값
# TODO(빈칸): ground의 99번째 백분위수를 구한다. np.percentile(배열, 퍼센트)를 쓴다.
noise = ____
print(f"바닥 노이즈 (99%): {noise:.2f} mm")
print(f"H_MIN 범위: {noise:.1f} mm보다 크고 12 mm보다 작게")
