"""D4 t14 — 문턱마다 정검출·오분류·미검출·오검출 네 수에서 정밀도와 재현율을 낸다. 3_evaluate.py 출력 표 읽기와 같은 계산.

실행: python t14_precision_recall.py
"""

# SCORE_MIN별 (정검출, 오분류, 미검출, 오검출). 정답 물체는 모두 9개다.
sweep = {0.3: (8, 1, 0, 4), 0.5: (7, 1, 1, 1), 0.9: (4, 0, 5, 0)}
for score_min, (correct, confused, missed, extra) in sweep.items():
    answers = correct + confused + missed  # 정답 물체 수
    # TODO(빈칸): 정밀도 = 모델이 낸 검출(정검출 + 오분류 + 오검출) 중 정검출의 비율
    precision = ____
    recall = correct / answers  # 재현율 = 정답 물체 중 정검출의 비율
    print(f"SCORE_MIN {score_min}: 정밀도 {precision:.2f}, 재현율 {recall:.2f}")

# 정답 물체를 가장 많이 놓친 문턱
print("놓친 물체가 가장 많은 문턱:", max(sweep, key=lambda s: sweep[s][2]))
