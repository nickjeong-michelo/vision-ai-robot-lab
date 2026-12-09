"""D3 t11 — blobs 폴더에 남은 덩어리를 이름 순서로 모은다. q로 끝냈다가 다시 실행하면 남은 것부터 이어 하는 방법이다.

실행: python t11_resume.py
"""

import tempfile
from pathlib import Path


def todo_list(blob_dir):
    # TODO(빈칸): blob_dir 안의 npz 파일을 이름 순서로 모은다. blob_dir.glob("*.npz")가 파일을 찾고, sorted(...)가 순서를 맞춘다.
    return ____


with tempfile.TemporaryDirectory() as tmp:
    blobs = Path(tmp)
    for name in ("s000_0.npz", "s000_1.npz", "s001_0.npz"):
        (blobs / name).touch()
    first = todo_list(blobs)
    print("첫 실행:", len(first), "개, 맨 앞", first[0].name)
    first[0].unlink()  # 하나를 labels로 옮긴 셈이다. 이어서 q
    again = todo_list(blobs)
    print("다시 실행:", len(again), "개, 맨 앞", again[0].name)
