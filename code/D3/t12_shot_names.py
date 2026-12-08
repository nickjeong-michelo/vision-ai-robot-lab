"""D3 t12 — 덩어리 파일 이름에서 사진 이름만 모은다. 2_crop_blobs.py의 cropped_shots()이고, D4가 x가 든 사진을 빼는 방법이다.

실행: python t12_shot_names.py
"""

labeled = ["s000_0.npz", "s000_1.npz", "s001_0.npz", "s006_1.npz"]  # labels 폴더
excluded = ["s006_0.npz", "s007_2.npz"]  # excluded 폴더


def shots_of(names):
    shots = set()  # 집합: 같은 사진은 한 번만 들어간다
    for n in names:
        # TODO(빈칸): 파일 이름 "s006_0.npz"를 밑줄로 나눈 목록에서 맨 앞 "s006"만 집합에 넣는다.
        shots.add(____)
    return shots


print("x가 든 사진:", sorted(shots_of(excluded)))
print("D4 학습에 쓰는 사진:", sorted(shots_of(labeled) - shots_of(excluded)))
