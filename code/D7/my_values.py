"""D7 직접 넣는 값 — 눈으로 보거나 자로 잰 값을 적는다. 코드는 없다.

실습 3, 4, 5에서 값이 생기면 아래 None을 바꿔 넣는다. 다른 파일이 읽는 것은 ARRIVE_DX_MM, ARRIVE_DY_MM, L3_*, NOOFFSET_*, AT_PICK_OK, AT_PLACE_OK다(3_arrival_error.py).
"""

# 실습 4: 5회 완주마다 끝단을 옆에서 눈으로 보고 True / False를 넣는다. 회 순서대로 5개씩.
# 2번(집는 높이)에서 끝단이 물체 바로 위였나, 5번(놓는 높이)에서 놓을 곳 바로 위였나. 예: [True, True, False, True, True]
AT_PICK_OK = [None, None, None, None, None]
AT_PLACE_OK = [None, None, None, None, None]
# 실습 4: 5회마다 2번(집는 높이)에서 끝단 바로 아래와 물체 중심 표시의 어긋남을 자로 잰다(mm). 끝단 − 물체 중심, 베이스 +X, +Y 방향이 +. 회 순서대로 5개씩
ARRIVE_DX_MM = [None, None, None, None, None]
ARRIVE_DY_MM = [None, None, None, None, None]
# 실습 3: 같은 물체 자리에서 D6 보정을 켠 1회와 nooffset(보정 없음) 1회의 2번 어긋남(mm). 같은 방법으로 잰다
L3_DX_MM = None
L3_DY_MM = None
NOOFFSET_DX_MM = None
NOOFFSET_DY_MM = None
# 실습 4 분류 2회(클래스마다 1회): 5번(놓는 높이)에서 끝단이 그 클래스 놓을 곳 바로 위였나. 회 순서대로 2개
SORT_AT_PLACE_OK = [None, None]
# 실습 5: 연습 로봇으로 설정 3가지를 바꿔 본 2~6번 예상 합계(s). 2_move_path.py 출력의 「예상 합계 2~6번」 값
SPEED_PLAN_S = [None, None, None]
# 실습 5: 줄자로 잰 높이(mm). 물체 높이는 base_target.json의 z_mm에서 작업대 면 Z를 구할 때 쓴다
OBJECT_HEIGHT_MM = None
HIGHEST_ITEM_MM = None  # 작업대 위 가장 높은 물건의 높이
