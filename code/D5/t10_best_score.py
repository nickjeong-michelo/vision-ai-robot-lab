"""D5 t10 — 후보 중 점수가 가장 높은 것을 고르고, 후보가 없으면 None을 돌려준다.

실행: python t10_best_score.py
"""

def choose(candidates):
    if not candidates:
        return None
    # TODO(빈칸): 점수 o["score"]가 가장 높은 후보를 고른다. key에 람다식을 쓴다.
    return max(candidates, key=____)


two = [{"u": 588.2, "score": 0.90}, {"u": 427.7, "score": 0.99}]
print("후보 둘:", choose(two))
print("후보 없음:", choose([]))
