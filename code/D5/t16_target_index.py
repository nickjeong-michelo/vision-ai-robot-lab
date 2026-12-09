"""D5 t16 — 고른 목표 물체가 물체 표의 몇 번째인지 찾는다. target.png의 '#번호'와 같은 번호다.

실행: python t16_target_index.py
"""

objects = [
    {"label": 2, "score": 0.98},
    {"label": 1, "score": 0.90},
    {"label": 3, "score": 0.97},
    {"label": 1, "score": 0.99},
]
target = max((o for o in objects if o["label"] == 1), key=lambda o: o["score"])

# TODO(빈칸): objects 중 target과 같은 물체(is)의 위치 번호 i를 찾는다. next(… for i, o in enumerate(objects) if …)를 쓴다. next(식)은 식이 내놓는 첫 값을 꺼낸다.
k = ____
print(f"목표 물체: #{k}  점수 {target['score']}")
