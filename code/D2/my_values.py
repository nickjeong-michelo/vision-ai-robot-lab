"""D2 우리 조 값 — 사람이 재거나 칠판에서 옮기는 값을 적는다. 다른 스크립트가 읽는다."""

# 사람이 재거나 칠판에서 옮기는 값. 실습이 끝나면 숫자로 바꾼다.
PLACED_COUNT = None  # 개. 강사가 칠판에 적은, 작업대에 놓은 물체 수
TAPE_CENTER_MM = None  # mm. 줄자로 잰 카메라 앞면에서 작업대 가운데까지 거리 (실습 1)
RULER_HEIGHTS_MM = [None, None, None]  # mm. 자로 잰 물체 높이. 물체 표(3_find_objects.py) 순서, 위에서 아래 (실습 2, 4)
CENTER_EDGE_OBJECT = 0  # 실습 4 장면 과제에서 가운데·가장자리에 놓은 물체가 RULER_HEIGHTS_MM의 몇 번째인지 (0부터)
