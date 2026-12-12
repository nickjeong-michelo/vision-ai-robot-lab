"""D3 — 칠판에서 옮기거나 자로 재서 숫자로 바꾸는 값. 실습에서 값을 정하면 그때 넣는다.

2_crop_blobs.py, 2a_decide_hmin.py, 4_review_labels.py가 이 중 일부 값을 읽고, 나머지는 강사가 확인할 때 본다. 값이 비어 있으면 그 값을 쓰는 출력만 건너뛴다.
"""

CLASS_COUNT = None  # 개. 칠판의 클래스 수
TARGET_PER_CLASS = None  # 개. 칠판의 클래스마다 모을 목표 덩어리 수
OBJECTS_PER_SHOT = None  # 개. 한 장에 놓은 물체 수 (실습 2)
PLACED_EXCEPTIONS = {}  # {사진 번호: 개수}. 한 장에 놓은 수가 위와 다른 사진만, 예: {6: 8}
CLASS_HEIGHT_MM = {}  # mm. 자로 잰 클래스별 물체 높이 (실습 1, D2 실습 2처럼 잰다). {클래스 번호: 높이}, 예: {1: 52, 2: 30}
WORKSPACE_WIDTH_MM = None  # mm. 줄자로 잰 D5에서 물체를 놓을 범위의 가로 (실습 2)
WORKSPACE_HEIGHT_MM = None  # mm. 같은 범위의 세로
CLASS_CUE = {}  # 높이 말고 클래스를 구별할 단서 (실습 1). {클래스 번호: "단서"}, 예: {1: "빨간색, 네모", 2: "파란색, 동그라미"}
