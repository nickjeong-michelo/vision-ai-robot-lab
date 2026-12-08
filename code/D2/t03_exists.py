"""D2 t03 — 파일이 없을 때만 새로 만든다. 1_capture_pair.py가 바닥을 한 번만 찍는 방법이다.

실행: python t03_exists.py   (두 번 실행해 본다)
"""

from pathlib import Path

import cv2
import numpy as np

FLOOR = Path("captures") / "t03_floor.tiff"
FLOOR.parent.mkdir(exist_ok=True)

# TODO(빈칸): FLOOR 파일이 있는지 묻는다. 있으면 True.
if not ____:
    cv2.imwrite(str(FLOOR), np.full((2, 2), 600.0, np.float32))
    print("새로 저장:", FLOOR)
else:
    print("있는 파일을 쓴다:", FLOOR)
