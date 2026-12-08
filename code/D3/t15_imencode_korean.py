"""D3 t15 — 한글 이름 파일에 그림을 저장한다. 4_review_labels.py가 review/1_상자.png를 저장하는 방법이다.

실행: python t15_imencode_korean.py
"""

import tempfile
from pathlib import Path

import cv2
import numpy as np

img = np.full((20, 30, 3), 255, np.uint8)
with tempfile.TemporaryDirectory() as tmp:
    out = Path(tmp) / "1_상자.png"
    # TODO(빈칸): 그림을 png 바이트로 바꾸고(cv2.imencode의 [1]) 그 배열을 out 파일에 쓴다(.tofile).
    ____
    print(out.name, "저장됨:", out.exists())
    back = cv2.imdecode(np.fromfile(out, np.uint8), cv2.IMREAD_COLOR)
    print("다시 읽은 크기:", back.shape[:2])
