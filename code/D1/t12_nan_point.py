"""D1 t12 — 못 잰 점을 클릭했을 때를 따로 처리한다.

실행: python t12_nan_point.py
"""

import numpy as np

depth = np.array([[412.0, np.nan],
                  [520.0, 0.0]], dtype=np.float32)


def read_z(u, v):
    z = depth[v, u]
    # TODO(빈칸): 못 잰 점(NaN이거나 0 이하)이면 None을 돌려준다.
    if ____:
        return None
    return float(z)


for u, v in [(0, 0), (1, 0), (1, 1)]:
    print(f"u={u}, v={v}:", read_z(u, v))  # 412.0, None, None
