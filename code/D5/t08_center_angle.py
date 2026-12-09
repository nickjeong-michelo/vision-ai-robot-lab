"""D5 t08 — minAreaRect로 중심(u, v)과 긴 변 각도를 구한다. 90° 더 돌리면 u, v는 그대로이고 각도만 바뀐다.

실행: python t08_center_angle.py
"""

import cv2


def long_side_angle(w, h, angle):
    if w < h:  # 긴 변이 h 쪽이면 90° 돌려 긴 변 기준으로
        angle += 90
    return (angle + 90) % 180 - 90  # −90° 이상 90° 미만


print("돌린 각도 → u, v, 긴 변 각도")
for deg in (30, 120):  # 120°는 30°에서 90° 더 돌린 것
    pts = cv2.boxPoints(((200, 150), (120, 60), deg))  # 중심 (200, 150), 120 × 60 사각형
    # TODO(빈칸): pts를 감싸는 가장 작은 회전 사각형을 구한다. D2·D3에서 쓴 cv2.minAreaRect에 pts를 넘긴다.
    rect = ____
    (u, v), (w, h), angle = rect
    print(f"{deg:3d}° → u {u:.1f}  v {v:.1f}  각도 {long_side_angle(w, h, angle):5.1f}")
