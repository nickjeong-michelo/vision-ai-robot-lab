"""D5 t17 — SCORE_MIN보다 점수가 낮은 검출을 버린다. detector.py detect()의 keep 줄과 같은 조건이다.

실행: python t17_score_min.py
"""

# 검출 8개의 (점수, 실제 물체인지). 놓인 물체는 6개다. 연습용 숫자다
detections = [(0.99, True), (0.98, True), (0.97, True), (0.91, True),
              (0.74, True), (0.62, False), (0.55, True), (0.31, False)]
REAL = 6

for SCORE_MIN in (0.5, 0.7, 0.9):
    # TODO(빈칸): 점수가 SCORE_MIN 이상인 검출만 남긴 리스트를 만든다. [d for d in detections if …] 모양이다.
    kept = ____
    found = sum(d[1] for d in kept)
    print(f"SCORE_MIN {SCORE_MIN}: 정검출 {found}  미검출 {REAL - found}  오검출 {len(kept) - found}")
