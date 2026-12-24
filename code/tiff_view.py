"""TIFF 뷰어 — depth map(float, mm) 같은 TIFF를 색으로 보여 주고, 마우스를 올린 픽셀의 값을 띄운다.

실행: python tiff_view.py D1/captures/depth.tiff   (파일 여러 개를 주면 n/p 키로 넘긴다)
키: n 다음, p 이전, q·Esc 종료. 빈 픽셀(NaN, 0 이하)은 검은색이다.
"""

import sys

import cv2
import numpy as np


def to_view(img: np.ndarray) -> np.ndarray:
    """1채널이면 잰 픽셀의 최솟값~최댓값을 JET 색으로 펴고, 3채널이면 그대로(8비트로) 보여 준다."""
    if img.ndim == 3:
        return cv2.convertScaleAbs(img) if img.dtype != np.uint8 else img
    img = img.astype(np.float32)
    valid = np.isfinite(img) & (img > 0)
    scaled = np.zeros(img.shape, np.uint8)
    if valid.any():
        near, far = img[valid].min(), img[valid].max()
        scaled[valid] = ((img[valid] - near) / max(far - near, 1e-6) * 255).astype(np.uint8)
    vis = cv2.applyColorMap(scaled, cv2.COLORMAP_JET)
    vis[~valid] = 0
    return vis


def main() -> None:
    paths = sys.argv[1:]
    if not paths:
        raise SystemExit("TIFF 파일 경로를 주세요. 예: python tiff_view.py D1/captures/depth.tiff")
    i, mouse = 0, [0, 0]
    cv2.namedWindow("tiff", cv2.WINDOW_NORMAL)
    cv2.setMouseCallback("tiff", lambda e, x, y, f, p: mouse.__setitem__(slice(None), [x, y]))
    while True:
        img = cv2.imread(paths[i], cv2.IMREAD_UNCHANGED)
        if img is None:
            raise SystemExit(f"읽지 못했습니다: {paths[i]}")
        base = to_view(img)
        valid = img[np.isfinite(img) & (img > 0)] if img.ndim == 2 else img.ravel()
        info = f"{paths[i]}  {img.shape} {img.dtype}  min {valid.min():.1f} max {valid.max():.1f}" if valid.size else f"{paths[i]}  빈 영상"
        print(info)
        while True:
            u = min(max(mouse[0], 0), img.shape[1] - 1)
            v = min(max(mouse[1], 0), img.shape[0] - 1)
            vis = base.copy()
            cv2.putText(vis, f"({u}, {v}) = {img[v, u]}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
            cv2.imshow("tiff", vis)
            key = cv2.waitKey(30) & 0xFF
            if key in (ord("q"), 27) or cv2.getWindowProperty("tiff", cv2.WND_PROP_VISIBLE) < 1:
                return
            if key in (ord("n"), ord("p")):
                i = (i + (1 if key == ord("n") else -1)) % len(paths)
                break


if __name__ == "__main__":
    main()
