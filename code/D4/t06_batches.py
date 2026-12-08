"""D4 t06 — 사진 순서를 섞고 BATCH장씩 끊어 읽는다. 2_train_maskrcnn.py의 학습 반복과 같은 줄.

실행: python t06_batches.py
"""

import numpy as np

BATCH = 2
rng = np.random.default_rng(0)
order = rng.permutation(5)  # 학습용 사진 5장의 번호를 섞는다
print("순서:", order.tolist())
for i in range(0, len(order), BATCH):
    # TODO(빈칸): 이번에 볼 사진 번호 BATCH개 (마지막은 모자랄 수 있다)
    batch = ____
    print(i // BATCH + 1, "번째:", batch.tolist())
