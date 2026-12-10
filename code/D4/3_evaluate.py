"""D4 실습 — 학습에 쓰지 않은 검증용 사진(val)으로 model.pt를 확인한다.

실행: python 3_evaluate.py   (2_train_maskrcnn.py를 먼저 실행한다)
연습: python 3_evaluate.py sample   (python 2_train_maskrcnn.py sample이 만든 sample/model.pt와 sample/dataset을 읽고, 결과도 sample/results에 쓴다. 실제 model.pt와 results는 건드리지 않는다)
결과: 화면과 results/summary.txt에 정검출·오분류·미검출·오검출 수와 표,
      results/s004.png ...에 사진마다 결과 그림
그림의 선 색: 초록 = 정검출, 주황 = 오분류, 빨강 = 오검출(모델만 찾음), 파랑 = 미검출(정답에만 있음)
선 옆 글자: 모델이 낸 클래스 번호와 점수. 놓친 물체는 정답 클래스 번호.
"""

import cv2
import numpy as np

from detector import detect, device, load_model
from photo_dataset import WORK_DIR, load_photo, load_split

IOU_MIN = 0.5  # 모델 마스크가 정답 마스크와 IoU(겹친 정도, 0~1)가 이 값 이상이어야 같은 물체로 본다
OUT_DIR = WORK_DIR / "results"  # 연습(sample)이면 sample/results
GREEN, ORANGE, RED, BLUE = (0, 160, 0), (0, 120, 255), (0, 0, 220), (220, 80, 0)


def iou(a: np.ndarray, b: np.ndarray) -> float:
    """두 마스크가 겹친 정도. 1 = 똑같음, 0 = 안 겹침."""
    inter = np.logical_and(a, b).sum()  # 둘 다 1인 픽셀 수 = 겹친 넓이
    union = np.logical_or(a, b).sum()  # 둘 중 하나라도 1인 픽셀 수 = 합친 넓이
    if union == 0:
        return 0.0
    # TODO(빈칸): 겹친 넓이 inter와 합친 넓이 union으로 IoU(0~1)를 낸다.
    return float(____)


def match(pred_masks: np.ndarray, true_masks: np.ndarray) -> dict[int, tuple[int, float]]:
    """점수 높은 검출부터, 아직 짝이 없는 정답 중 가장 많이 겹치는 것과 짝짓는다. {검출 번호: (정답 번호, IoU)}."""
    pairs, used = {}, set()
    for p, pm in enumerate(pred_masks):
        best, best_iou = -1, IOU_MIN
        for t, tm in enumerate(true_masks):
            if t not in used and (v := iou(pm, tm)) >= best_iou:
                best, best_iou = t, v
        if best >= 0:
            pairs[p] = (best, best_iou)
            used.add(best)
    return pairs


def outline(img: np.ndarray, mask: np.ndarray, color: tuple, text: str) -> None:
    contours, _ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cv2.drawContours(img, contours, -1, (0, 0, 0), 7)  # 검은 바탕선: 물체 색과 선 색이 비슷해도 보이게
    cv2.drawContours(img, contours, -1, color, 3)
    x, y, _, _ = cv2.boundingRect(np.vstack(contours))
    org = (x, max(y - 8, 24))
    cv2.putText(img, text, org, cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 0), 5)
    cv2.putText(img, text, org, cv2.FONT_HERSHEY_SIMPLEX, 0.9, color, 2)


def main() -> None:
    dev = device()
    model, classes = load_model(dev)
    names = {**classes, 0: "미검출"}  # 표의 0번 열 = 모델이 못 찾은 것
    table = np.zeros((max(classes) + 1, max(classes) + 1), int)  # [정답, 예측], 0번 행 = 오검출
    ious = []
    if (OUT_DIR / "summary.txt").exists():
        out = OUT_DIR.as_posix()
        print(f"주의: {out} 폴더에 지난 결과가 있고, 이번 실행이 덮어씁니다. 남기려면 다음부터 실행하기 전에 `mv {out} {out}_0.5`처럼 폴더 이름을 바꿔 두세요.")
    OUT_DIR.mkdir(exist_ok=True)
    for shot in load_split()["val"]:
        color, true_masks, true_labels = load_photo(shot)
        masks, labels, scores = detect(model, color, dev)
        pairs = match(masks, true_masks.astype(bool))
        img = color.copy()
        for p, (mask, label, score) in enumerate(zip(masks, labels, scores)):
            if p in pairs:
                t, v = pairs[p]
                table[true_labels[t], label] += 1
                ious.append(v)
                outline(img, mask, GREEN if label == true_labels[t] else ORANGE, f"{label} {score:.2f}")
            else:
                table[0, label] += 1
                outline(img, mask, RED, f"{label} {score:.2f}")
        for t in set(range(len(true_labels))) - {t for t, _ in pairs.values()}:
            table[true_labels[t], 0] += 1
            outline(img, true_masks[t], BLUE, f"{true_labels[t]} missed")
        cv2.imwrite(str(OUT_DIR / f"{shot}.png"), img)

    rows = list(classes)
    correct = sum(table[k, k] for k in rows)
    confused = sum(table[t, p] for t in rows for p in rows if t != p)
    lines = [
        f"검증용 사진 {len(load_split()['val'])}장, 정답 물체 {table[1:].sum()}개",
        f"정검출 {correct}, 오분류 {confused}, 미검출 {table[1:, 0].sum()}, 오검출 {table[0, 1:].sum()}",
        f"짝지은 물체의 마스크 평균 IoU {np.mean(ious):.2f}" if ious else "짝지은 물체 없음",
        "",
        "행 = 정답, 열 = 모델 (0행 = 정답에 없는데 찾은 것)",
        "\t" + "\t".join(names[p] for p in rows + [0]),
    ]
    lines += [names[t] + "\t" + "\t".join(str(table[t, p]) for p in rows + [0]) for t in rows]
    lines.append("오검출\t" + "\t".join(str(table[0, p]) for p in rows) + "\t-")
    text = "\n".join(lines)
    print(text)
    (OUT_DIR / "summary.txt").write_text(text + "\n", encoding="utf-8")
    print(f"그림: {OUT_DIR.as_posix()}/ 폴더")


if __name__ == "__main__":
    main()
