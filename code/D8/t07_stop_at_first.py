"""D8 t07 — 한 단계가 멈추면 다음 단계로 가지 않는다.

실행: python t07_stop_at_first.py
"""

stages = ["촬영", "검출", "좌표변환", "모션+DO"]
reasons = {3: "T_base_cam.json이 없습니다"}  # 3단계가 멈췄다
result = "완주"

for i, name in enumerate(stages, 1):
    reason = reasons.get(i, "")
    print(f"[{i}/4 {name}] 실행")
    # TODO(빈칸): 멈춘 이유가 있을 때 True인 조건을 쓴다. 빈 문자열은 False다.
    if ____:
        result = f"{i}단계 {name}"
        print("다음 단계는 실행하지 않았습니다.")
        break
print("결과:", result)
