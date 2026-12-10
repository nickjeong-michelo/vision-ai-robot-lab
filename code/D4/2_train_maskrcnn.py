"""D4 실습 — dataset 폴더의 학습용 사진으로 Mask R-CNN을 전이학습하고 model.pt로 저장한다.

실행: python 2_train_maskrcnn.py   (1_export_dataset.py를 먼저 실행한다)
      GPU를 못 쓰면 학습하지 않고 멈춘다. 그래도 CPU로 돌리려면(매우 느리다) python 2_train_maskrcnn.py --cpu
연습: python 2_train_maskrcnn.py sample   (sample/dataset으로 학습해 sample/model.pt와 sample/train_log.csv에 저장한다. 실제 model.pt와 train_log.csv는 건드리지 않는다. GPU가 없으면 python 2_train_maskrcnn.py sample --cpu)
화면: 한 바퀴(epoch)마다 평균 손실과 걸린 시간. 손실이 바퀴마다 대체로 줄어들면 학습이 되고 있는 것이다.
결과: model.pt, train_log.csv (바퀴 번호, 평균 손실, 걸린 초. 바퀴마다 다시 쓴다). 제출 파일. 연습이면 sample 폴더 안에 쓴다
아래 값은 고치지 않고 그대로 쓴다. 다만 GPU 메모리가 모자라 CUDA out of memory가 나면 강사에게 알린 뒤, 강사가 허락할 때만 BATCH를 바꾼다.
"""

import csv
import sys
import time

import numpy as np
import torch

from detector import MODEL_PATH, build_model, device, save_model, to_tensor
from photo_dataset import PRACTICE, WORK_DIR, load_classes, load_photo, load_split, mask_box

EPOCHS = 10  # 학습용 사진 전체를 몇 바퀴 보나
BATCH = 2  # 한 번에 보는 사진 수
LR = 0.005  # 학습률
SEED = 0
LOG_PATH = WORK_DIR / "train_log.csv"  # 연습(sample)이면 sample/train_log.csv


def target(masks: np.ndarray, labels: np.ndarray, dev: torch.device) -> dict[str, torch.Tensor]:
    """정답 한 장: 물체마다 상자·클래스 번호·마스크."""
    return {
        "boxes": torch.tensor([mask_box(m) for m in masks], dtype=torch.float32, device=dev),
        "labels": torch.from_numpy(labels).to(dev),
        "masks": torch.from_numpy(masks).to(dev),
    }


def write_log(rows: list[tuple[int, float, float]]) -> None:
    """바퀴마다 (바퀴 번호, 평균 손실, 걸린 초)를 train_log.csv에 다시 쓴다."""
    with open(LOG_PATH, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["epoch", "loss", "seconds"])
        writer.writerows(rows)


def main() -> None:
    torch.manual_seed(SEED)
    rng = np.random.default_rng(SEED)
    dev = device()
    if dev.type == "cpu" and "--cpu" not in sys.argv:
        raise SystemExit("GPU 없이는 학습하지 않습니다. 위 안내대로 torch를 다시 설치하세요. "
                         f"그래도 CPU로 돌리려면: python 2_train_maskrcnn.py{' sample' if PRACTICE else ''} --cpu")
    classes = load_classes()
    shots = load_split()["train"]
    photos = [load_photo(s) for s in shots]  # 사진이 수십 장이라 메모리에 모두 올린다
    print(f"학습용 사진 {len(photos)}장, 클래스 {classes}")

    model = build_model(max(classes) + 1, pretrained=True).to(dev).train()
    params = [p for p in model.parameters() if p.requires_grad]
    optimizer = torch.optim.SGD(params, lr=LR, momentum=0.9, weight_decay=0.0005)

    log = []
    for epoch in range(1, EPOCHS + 1):
        start, losses = time.time(), []
        order = rng.permutation(len(photos))
        for i in range(0, len(order), BATCH):
            batch = [photos[j] for j in order[i : i + BATCH]]
            images = [to_tensor(color, dev) for color, _, _ in batch]
            targets = [target(masks, labels, dev) for _, masks, labels in batch]
            loss = sum(model(images, targets).values())  # 상자·클래스·마스크 손실의 합
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
            losses.append(loss.item())
        mean_loss, seconds = float(np.mean(losses)), time.time() - start
        print(f"{epoch}/{EPOCHS}바퀴  손실 {mean_loss:.3f}  {seconds:.0f}초")
        log.append((epoch, round(mean_loss, 4), round(seconds, 1)))
        write_log(log)

    save_model(model, classes)
    print(f"저장: {MODEL_PATH.as_posix()}")


if __name__ == "__main__":
    main()
