"""D4 t04 — 덩어리 상자에 여백을 더해 자르되 사진 밖으로 나가지 않게 한다. 1_export_dataset.py의 rebuild()와 같은 줄.

실행: python t04_crop_margin.py
"""

MARGIN = 5
rows, cols = 100, 120
x, y, w, h = 110, 40, 8, 20  # 덩어리 상자 (오른쪽 끝에 가깝다)

x0, y0 = max(x - MARGIN, 0), max(y - MARGIN, 0)
# TODO(빈칸): 오른쪽 아래 끝은 사진 크기(cols, rows)를 넘지 않게 한다.
x1, y1 = ____
print("자른 상자:", x0, y0, x1, y1)
print("폭, 높이:", x1 - x0, y1 - y0)
print("오른쪽 여백:", x1 - (x + w), "(MARGIN", MARGIN, "보다 작다)")
