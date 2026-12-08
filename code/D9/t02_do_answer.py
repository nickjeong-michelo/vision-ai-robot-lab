"""D9 t02 — I/O 화면을 본 사람의 y/n 답을 예 / 아니오로 바꾼다.

실행: python t02_do_answer.py
"""

def to_do(answer: str) -> str | None:
    answer = answer.strip().lower()
    if answer not in ("y", "n"):
        return None  # 1_demo.py는 이 경우 다시 묻는다
    # TODO(빈칸): y이면 「예」, n이면 「아니오」가 되는 조건.
    return "예" if ____ else "아니오"


for a in ["y", " N ", "x", ""]:
    print(repr(a), "→", to_do(a))
