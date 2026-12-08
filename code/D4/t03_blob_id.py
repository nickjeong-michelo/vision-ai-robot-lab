"""D4 t03 — 파일 이름에서 사진 이름과 덩어리 번호를 꺼낸다. 1_export_dataset.py의 blob_id()와 같은 줄.

실행: python t03_blob_id.py
"""

from pathlib import Path

ids = []
for name in ["s003_2.npz", "s012_0.npz", "s100_11.npz"]:
    path = Path("labels/1_상자") / name
    # TODO(빈칸): 확장자를 뺀 이름(path.stem)을 "_" 기준으로 둘로 나눈다.
    shot, k = ____
    print(shot, int(k))
    ids.append((shot, int(k)))
print("모은 덩어리:", ids)
