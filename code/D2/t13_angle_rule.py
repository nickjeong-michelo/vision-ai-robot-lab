"""D2 t13 — minAreaRect의 각도를 '긴 변 방향, −90°~90°' 하나로 맞춘다.

실행: python t13_angle_rule.py
"""

import cv2


def long_side_angle(w, h, angle):
    if w < h:  # 긴 변이 h 쪽이면 90° 돌려 긴 변 기준으로
        angle += 90
    # TODO(빈칸): angle을 −90 이상 90 미만으로 맞춘다. % 180을 쓴다.
    return ____


print("돌린 각도 → minAreaRect → 긴 변")
for deg in (0, 30, 90, 150, 210):
    _, (w, h), angle = cv2.minAreaRect(cv2.boxPoints(((200, 150), (120, 60), deg)))
    print(f"{deg:3d}° → {angle:5.1f} → {long_side_angle(w, h, angle):5.1f}")
