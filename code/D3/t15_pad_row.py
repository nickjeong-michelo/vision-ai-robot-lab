"""D3 t15 — 마지막 줄이 가득 찰 때까지 빈칸을 덧붙인다. 4_review_labels.py가 그림의 줄 길이를 맞추는 일이다.

실행: python t15_pad_row.py
"""

COLS = 10  # 한 줄에 놓는 칸 수

for count in (14, 20, 3):
    cells = ["덩어리"] * count
    # TODO(빈칸): while 조건. 칸 수(len(cells))가 COLS의 배수가 아닌 동안 반복한다. 나머지 연산은 %, 다르다는 !=이다.
    while ____:
        cells.append("빈칸")
    print(f"{count}개 → 빈칸 {cells.count('빈칸')}개 → {len(cells)}칸 = {len(cells) // COLS}줄")
