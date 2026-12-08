"""D4 t03 — x로 뺐거나 라벨 없는 덩어리가 있는 사진을 통째로 뺀다. 1_export_dataset.py의 main()과 같은 줄.

실행: python t03_left_out.py
"""

labeled = {"s000": {0: 1, 1: 2}, "s001": {0: 3}, "s002": {0: 1, 1: 1, 2: 2}}  # 사진 -> 덩어리 번호별 클래스
left_out = {"s001", "s004"}  # excluded, blobs 폴더에 덩어리가 남은 사진
kept, skipped = [], []
for shot in sorted(labeled.keys() | left_out):
    # TODO(빈칸): left_out에 들어 있는 사진이면 True
    if ____:
        skipped.append(shot)
        continue
    kept.append(shot)
print("내보냄:", kept)
print("뺌:", skipped)
