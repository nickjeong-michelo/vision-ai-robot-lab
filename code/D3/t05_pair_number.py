"""D3 t05 — depth 파일 이름에서 번호를 뽑아 짝 컬러 파일과 사진 이름을 만든다. 2_crop_blobs.py가 사진마다 하는 일이다.

실행: python t05_pair_number.py
"""

from pathlib import Path

depth_path = Path("captures") / "depth_003.tiff"

parts = depth_path.stem.split("_")  # 확장자 뺀 이름 depth_003을 밑줄(_)로 나눈 목록
print("나눈 결과:", parts)
# TODO(빈칸): parts에서 번호 "003"이 있는 칸을 가리킨다. 번호는 0부터 센다.
number = ____
print("번호:", number)
print("짝 컬러 파일:", f"color_{number}.png")
print("사진 이름:", f"s{number}")
