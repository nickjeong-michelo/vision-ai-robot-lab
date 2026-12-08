"""D4 t06 — 한 바퀴의 배치별 손실을 평균 내 바퀴 손실로 낸다. 2_train_maskrcnn.py의 np.mean(losses)와 같은 줄.

실행: python t06_loss_mean.py
"""

import numpy as np

# 바퀴마다 배치별 손실 (사진 5장, BATCH 2 -> 배치 3번)
epoch_losses = [[4.1, 3.2, 2.8], [2.0, 1.7, 1.5], [1.2, 1.1, 1.3]]
means = []
for epoch, losses in enumerate(epoch_losses, 1):
    # TODO(빈칸): 이번 바퀴의 평균 손실
    mean = ____
    means.append(mean)
    print(f"{epoch}/3바퀴  손실 {mean:.3f}")
print(f"1바퀴 -> 3바퀴 손실이 {1 - means[-1] / means[0]:.0%} 줄었다")
