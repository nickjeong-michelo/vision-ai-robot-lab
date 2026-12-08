"""D3 t05 — 깊이 파일 이름에서 번호를 뽑아 짝 컬러 파일과 사진 이름을 만든다. 2_crop_blobs.py가 사진마다 하는 일이다.

실행: python t05_pair_number.py
"""

from pathlib import Path

depth_path = Path("captures") / "depth_003.tiff"

# TODO(빈칸): 파일 이름(확장자 뺀 depth_003)을 밑줄(_)로 나눠 번호 "003"만 뽑는다.
number = ____
print("번호:", number)
print("짝 컬러 파일:", f"color_{number}.png")
print("사진 이름:", f"s{number}")
