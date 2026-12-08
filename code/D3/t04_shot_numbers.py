"""D3 t04 — 이미 찍은 사진 수로 다음 번호를 정한다. 1_capture_shots.py를 다시 실행하면 번호가 이어지는 방법이다.

실행: python t04_shot_numbers.py
"""

import tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as tmp:
    save_dir = Path(tmp)
    for i in range(3):  # 이미 찍은 3장
        (save_dir / f"color_{i:03d}.png").touch()

    shot_files = list(save_dir.glob("color_*.png"))  # 이미 찍은 color 파일 목록
    # TODO(빈칸): 이미 찍은 파일 개수가 다음에 붙일 번호다.
    index = ____
    print("다음 번호:", index)
    print(f"color_{index:03d}.png", f"depth_{index:03d}.tiff")
