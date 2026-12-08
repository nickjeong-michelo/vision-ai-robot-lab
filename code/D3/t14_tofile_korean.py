"""D3 t14 — png 배열을 한글 이름 파일에 쓴다. 4_review_labels.py가 review/1_상자.png를 저장하는 방법이다.

실행: python t14_tofile_korean.py
"""

import tempfile
from pathlib import Path

import cv2
import numpy as np

img = np.full((20, 30, 3), 255, np.uint8)
png = cv2.imencode(".png", img)[1]  # t13에서 만든 png 배열
with tempfile.TemporaryDirectory() as tmp:
    out = Path(tmp) / "1_상자.png"
    # TODO(빈칸): png 배열을 out 파일에 쓴다. 배열의 .tofile(파일)을 쓴다.
    ____
    print(out.name, "저장됨:", out.exists())
    back = cv2.imdecode(np.fromfile(out, np.uint8), cv2.IMREAD_COLOR)
    print("다시 읽은 크기:", back.shape[:2])
