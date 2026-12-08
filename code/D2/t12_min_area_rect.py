"""D2 t12 — 덩어리 윤곽을 감싸는 가장 작은 회전 사각형을 구한다.

실행: python t12_min_area_rect.py
"""

import cv2

points = cv2.boxPoints(((200, 150), (120, 60), 30))  # 120 × 60 사각형을 30° 돌린 꼭짓점 4개

# TODO(빈칸): 점들을 감싸는 가장 작은 회전 사각형을 구한다.
(u, v), (w, h), angle = ____
print(f"중심: ({u:.1f}, {v:.1f})")
print(f"크기: {w:.1f} × {h:.1f}")
print(f"각도: {angle:.1f}")  # OpenCV 버전에 따라 w·h가 바뀌고 각도가 달라진다
