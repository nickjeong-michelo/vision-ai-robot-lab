"""D6 — 자로 잰 값과 강사가 칠판에 적은 값을 넣는 곳. 이 파일을 고친 뒤 5_make_offset.py, 6_error_map.py를 실행한다.

값은 회 순서대로 넣는다. 아직 못 잰 값은 None으로 둔다.
"""

# 실습 4: 5회 오차(mm). 끝단 바로 아래 위치 − 물체 중심 + 표시를 자로 잰다. 부호는 작업대의 베이스 +X, +Y 화살표 기준.
# 회 순서대로 5개씩 넣는다. 예: [4.5, 5.0, 3.8, 6.1, 4.9]
ERROR_DX_MM = [None, None, None, None, None]
ERROR_DY_MM = [None, None, None, None, None]
# 실습 4: 2단계 통과 기준. 5회 모두 거리가 몇 mm 이내여야 하는지, 강사가 칠판에 적은 값(mm)
PASS_LIMIT_MM = None
# 실습 4: 5회 각각 끝단 아래에서 물체 윗면까지 높이(mm). 줄자를 세워 잰다. 띄우는 높이 CLEARANCE_MM(100)과 같아야 한다. 예: [101.0, 99.5, 100.5, 99.0, 100.0]
HEIGHT_RULER_MM = [None, None, None, None, None]
# 실습 4: 5회째 자리 그대로 「python 3_move_above.py real repeat」 3번. 회마다 ΔX, ΔY(mm)
REPEAT_DX_MM = [None, None, None]
REPEAT_DY_MM = [None, None, None]
# 실습 4: 5회째 자리 그대로 「python 3_move_above.py real low」 2번(띄우는 높이 50 mm). 회마다 ΔX, ΔY(mm)
LOW_DX_MM = [None, None]
LOW_DY_MM = [None, None]
# 실습 5: 물체를 회 1, 2, 3의 자리에 다시 놓고 「python 3_move_above.py real offset」 3번. 회마다 ΔX, ΔY(mm)
OFFSET_DX_MM = [None, None, None]
OFFSET_DY_MM = [None, None, None]
