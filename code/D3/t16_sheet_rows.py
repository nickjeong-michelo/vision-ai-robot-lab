"""D3 t16 — 칸 목록을 COLS칸씩 한 줄로 자른다. 4_review_labels.py의 sheet()가 줄을 만드는 방법이다.

실행: python t16_sheet_rows.py
"""

COLS = 4  # 한 줄에 놓는 칸 수
cells = list("ABCDEFGHIJKL")  # 이미 12칸으로 채워진 칸 목록

# TODO(빈칸): r이 0부터 COLS씩 늘어나는 동안(range(0, 칸 수, COLS)) 칸 목록에서 r번째부터 COLS칸만 잘라 낸 조각을 모아 목록으로 만든다. 빈칸에 들어갈 것은 한 줄을 자르는 식이다.
rows = [____ for r in range(0, len(cells), COLS)]
print("줄 수:", len(rows))
for row in rows:
    print(row)
