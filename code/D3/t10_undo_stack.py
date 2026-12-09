"""D3 t10 — 옮긴 기록을 쌓아 두고 z로 가장 최근 것을 되돌린다. 3_label_blobs.py의 moved 목록이다.

실행: python t10_undo_stack.py
"""

import tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as tmp:
    blobs, labels = Path(tmp) / "blobs", Path(tmp) / "labels"
    blobs.mkdir()
    labels.mkdir()
    moved = [(blobs / n, labels / n) for n in ("s000_0.npz", "s000_1.npz")]  # (원래 자리, 옮긴 자리)
    for src, dst in moved:
        src.touch()
        src.rename(dst)  # 키를 눌러 labels로 옮겼다

    # TODO(빈칸): 가장 최근에 옮긴 기록 하나를 목록에서 꺼내(목록 메서드 .pop(), 꺼낸 것은 목록에서 빠진다) (원래 자리, 옮긴 자리)로 받는다.
    src, dst = ____
    dst.rename(src)  # z: 되돌리기
    print("z 뒤 blobs:", sorted(p.name for p in blobs.glob("*.npz")))
