"""D5 t02 — 바닥 파일이 있으면 다시 찍지 않는다. 1_capture_scene.py가 바닥을 한 번만 찍는 방법이다.

실행: python t02_floor_once.py   (두 번 실행해 본다)
"""

from pathlib import Path

import cv2
import numpy as np

FLOOR = Path("captures") / "t02_floor.tiff"
FLOOR.parent.mkdir(exist_ok=True)

# TODO(빈칸): FLOOR 파일이 없을 때만 True가 되게 쓴다. FLOOR.exists()를 쓴다.
if ____:
    cv2.imwrite(str(FLOOR), np.full((2, 2), 600.0, np.float32))
    print("바닥을 찍어 저장:", FLOOR)
else:
    print("찍어 둔 바닥을 쓴다:", FLOOR)
