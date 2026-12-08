"""D2 실습 3 3_find_objects.py의 완성본. 2_crop_blobs.py가 이 파일의 find_objects 함수를 쓴다.

H_MIN, MIN_AREA는 D2에서 우리 조가 맞춘 값으로 고친다.
"""

import cv2
import numpy as np

H_MIN = 5.0  # mm. 바닥보다 이만큼 넘게 높으면 물체로 본다
MIN_AREA = 500  # px. 이보다 작은 덩어리는 버린다
KERNEL = np.ones((5, 5), np.uint8)  # 열기 연산 크기. 이보다 작은 점이 지워진다


def long_side_angle(w: float, h: float, angle: float) -> float:
    """minAreaRect의 각도를 '긴 변 방향, −90°~90°'로 바꾼다. 화면에서 +는 시계 방향.

    OpenCV 버전마다 minAreaRect의 각도 범위와 w·h 기준이 달라서 하나로 맞춘다.
    """
    if w < h:
        angle += 90
    return (angle + 90) % 180 - 90


def find_objects(floor: np.ndarray, depth: np.ndarray) -> tuple[list[dict], np.ndarray]:
    """바닥 depth와 장면 depth로 물체를 찾는다. (물체 목록, 마스크)를 돌려준다."""
    valid = np.isfinite(floor) & np.isfinite(depth) & (floor > 0) & (depth > 0)
    height = np.where(valid, floor - depth, 0).astype(np.float32)

    mask = (height > H_MIN).astype(np.uint8) * 255
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, KERNEL)
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    objects = []
    for contour in contours:
        area = cv2.contourArea(contour)
        if area < MIN_AREA:
            continue
        rect = cv2.minAreaRect(contour)
        (u, v), (w, h), angle = rect
        region = np.zeros(mask.shape, np.uint8)
        cv2.drawContours(region, [contour], -1, 255, cv2.FILLED)
        inside = (region > 0) & valid
        if not inside.any():
            continue
        objects.append({
            "u": u,
            "v": v,
            "z": float(np.median(depth[inside])),  # 중심 한 점 대신 덩어리 안 중앙값
            "height": float(np.median(height[inside])),
            "angle": long_side_angle(w, h, angle),
            "area": area,
            "contour": contour,
            "rect": rect,
        })
    objects.sort(key=lambda o: (o["v"], o["u"]))  # 위에서 아래 순서로 번호를 붙인다
    return objects, mask
