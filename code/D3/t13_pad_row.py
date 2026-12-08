"""D3 t13 — 마지막 줄을 채울 빈칸 수를 센다. 4_review_labels.py가 그림의 줄 길이를 맞추는 식이다.

실행: python t13_pad_row.py
"""

COLS = 10  # 한 줄에 놓는 칸 수

for count in (14, 20, 3):
    # TODO(빈칸): 마지막 줄을 COLS칸으로 채울 빈칸 수. count가 COLS의 배수면 0. -count % COLS를 쓴다.
    pad = ____
    print(f"{count}개 → 빈칸 {pad}개 → {count + pad}칸 = {(count + pad) // COLS}줄")
