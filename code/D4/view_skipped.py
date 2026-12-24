"""D4 뷰어 — 1_export_dataset.py가 뺀 사진의 contour 파일(D3 excluded, blobs)을 하나씩 본다. 파일은 바꾸지 않는다.

실행: python view_skipped.py   (code/D4 폴더에서)
키: 다음 = 스페이스·n·→, 이전 = b·←, 끝 = q·Esc
왼쪽: 잘라 낸 contour(색 사진, 마스크 테두리는 노랑). 오른쪽: 원본 사진. 그 사진의 contour마다 중심에 라벨을 적는다(x = 제외, ? = 라벨 없음, 빨강 = 지금 보는 것).
"""

from pathlib import Path

import cv2
import numpy as np

D3 = Path("../D3")
SHOTS = D3 / "captures"
VIEW_H = 600  # 화면 높이(px)


def tag_of(path: Path) -> str:
    return {"excluded": "x", "blobs": "?"}.get(path.parent.name, path.parent.name)


def main() -> None:
    files = sorted([*(D3 / "excluded").glob("*.npz"), *(D3 / "blobs").glob("*.npz")], key=lambda p: p.name)
    if not files:
        raise SystemExit(f"{D3.as_posix()}/excluded, blobs에 contour 파일이 없습니다. code/D4 폴더에서 실행했는지 보세요.")
    every = [*files, *(D3 / "labels").glob("*/*.npz")]
    i = 0
    while True:
        path = files[i]
        shot = path.stem.split("_")[0]
        with np.load(path) as d:
            crop, mask = d["color"].copy(), d["mask"]
            info = f"{path.parent.name}/{path.name}  height {float(d['height_mm']):.1f} mm  area {float(d['area']):.0f}  edge {bool(d['edge'])}"
        outline, _ = cv2.findContours((mask > 0).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        cv2.drawContours(crop, outline, -1, (0, 255, 255), 2)

        photo = cv2.imread(str(SHOTS / f"color_{shot[1:]}.png"))
        if photo is None:
            photo = np.zeros((1024, 1280, 3), np.uint8)
        for p in every:
            if p.stem.split("_")[0] != shot:
                continue
            with np.load(p) as d:
                u, v = int(d["u"]), int(d["v"])
            color = (0, 0, 255) if p == path else (0, 255, 0)
            cv2.circle(photo, (u, v), 10, color, -1)
            cv2.putText(photo, f"{p.stem} {tag_of(p)}", (u + 14, v + 8), cv2.FONT_HERSHEY_SIMPLEX, 1.0, color, 2)

        left = cv2.resize(crop, (max(1, crop.shape[1] * VIEW_H // crop.shape[0]), VIEW_H))
        right = cv2.resize(photo, (photo.shape[1] * VIEW_H // photo.shape[0], VIEW_H))
        screen = np.hstack([left, right])
        cv2.putText(screen, f"[{i + 1}/{len(files)}] {info}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        print(f"[{i + 1}/{len(files)}] {info}")
        cv2.imshow("skipped", screen)
        key = cv2.waitKeyEx(0)
        if key in (ord("q"), 27) or cv2.getWindowProperty("skipped", cv2.WND_PROP_VISIBLE) < 1:
            break
        if key in (ord("b"), 2424832):  # 2424832 = ←
            i = (i - 1) % len(files)
        else:
            i = (i + 1) % len(files)
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
