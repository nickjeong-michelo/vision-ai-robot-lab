"""D5 t02 — 오류 합이 같으면 마스크 평균 IoU가 높은 모델을 고른다. min의 key에 (오류 합, 둘째 기준)을 준다.

실행: python t02_tie_break.py
"""

# (이름, 미검출, 오분류, 오검출, 마스크 평균 IoU). 연습용 숫자다
models = [
    ("민수", 2, 1, 1, 0.81),
    ("지연", 1, 1, 2, 0.88),
    ("태호", 3, 0, 1, 0.90),
    ("서윤", 2, 2, 1, 0.92),
]


def errors(m):
    return m[1] + m[2] + m[3]


def rank(m):
    # TODO(빈칸): 오류 합이 같을 때 쓸 둘째 기준. min은 작은 값을 고르므로 IoU m[4]가 클수록 작아지게 부호를 바꾼다.
    return (errors(m), ____)


best = min(models, key=rank)
print("고른 model.pt:", best[0])
