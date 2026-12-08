"""D4·D5 — Mask R-CNN 검출 모델을 만들고, 저장하고, 사진 한 장에서 물체를 찾는다.

모델은 torchvision이 COCO 사진으로 미리 학습해 둔 Mask R-CNN이다. 마지막 판단 부분(클래스·마스크를 내는 층)만
우리 클래스 수에 맞게 새로 붙이고 우리 사진으로 이어서 학습한다(전이학습).

설치 (D4 첫 시간, 노트북마다 한 번):
  python -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cu128
  cu128은 드라이버가 CUDA 12.8 이상을 지원할 때 쓴다(nvidia-smi 맨 위 줄의 CUDA Version). 더 낮으면 강사가 알려 주는 판 이름을 쓰고, CUDA Version보다 높은 판은 깔지 않는다.
  처음 학습할 때 사전학습 가중치(약 170 MB)를 인터넷에서 받는다.
"""

from pathlib import Path

import numpy as np
import torch
from torchvision.models.detection import (
    MaskRCNN_ResNet50_FPN_Weights,
    maskrcnn_resnet50_fpn,
)
from torchvision.models.detection.faster_rcnn import FastRCNNPredictor
from torchvision.models.detection.mask_rcnn import MaskRCNNPredictor

MODEL_PATH = Path("model.pt")
SCORE_MIN = 0.5  # 이 점수보다 낮은 검출은 버린다 (0~1)


def device() -> torch.device:
    if torch.cuda.is_available():
        return torch.device("cuda")
    print("GPU를 쓸 수 없습니다. CPU로 돌리면 매우 느립니다. torch를 CUDA판으로 설치했는지 확인하세요.")
    return torch.device("cpu")


def build_model(num_classes: int, pretrained: bool) -> torch.nn.Module:
    """num_classes = 가장 큰 클래스 번호 + 1 (0번은 배경). pretrained=True면 COCO 가중치에서 시작한다."""
    weights = MaskRCNN_ResNet50_FPN_Weights.DEFAULT if pretrained else None
    model = maskrcnn_resnet50_fpn(weights=weights, weights_backbone=None)  # 저장한 모델을 읽을 때는 아무것도 받지 않는다
    box_in = model.roi_heads.box_predictor.cls_score.in_features
    model.roi_heads.box_predictor = FastRCNNPredictor(box_in, num_classes)
    mask_in = model.roi_heads.mask_predictor.conv5_mask.in_channels
    model.roi_heads.mask_predictor = MaskRCNNPredictor(mask_in, 256, num_classes)
    return model


def to_tensor(color: np.ndarray, dev: torch.device) -> torch.Tensor:
    """OpenCV 컬러(BGR, 세로×가로×3, 0~255) -> 모델 입력(RGB, 3×세로×가로, 0~1)."""
    rgb = np.ascontiguousarray(color[:, :, ::-1].transpose(2, 0, 1))
    return torch.from_numpy(rgb).to(dev).float() / 255


def save_model(model: torch.nn.Module, classes: dict[int, str]) -> None:
    torch.save({"state_dict": model.state_dict(), "classes": classes}, MODEL_PATH)


def load_model(dev: torch.device) -> tuple[torch.nn.Module, dict[int, str]]:
    """D4에서 학습한 model.pt를 읽는다. (모델, 클래스 번호 → 이름)."""
    if not MODEL_PATH.exists():
        raise SystemExit("model.pt가 없습니다. D4의 model.pt나 강사의 예비 model.pt를 code/D5에 복사하세요.")
    saved = torch.load(MODEL_PATH, map_location=dev)
    classes = {int(k): name for k, name in saved["classes"].items()}
    model = build_model(max(classes) + 1, pretrained=False)
    model.load_state_dict(saved["state_dict"])
    return model.to(dev).eval(), classes


@torch.no_grad()
def detect(model: torch.nn.Module, color: np.ndarray, dev: torch.device):
    """사진 한 장에서 물체를 찾는다. (마스크들 bool 물체 수×세로×가로, 클래스 번호들, 점수들), 점수 높은 순."""
    out = model([to_tensor(color, dev)])[0]
    keep = out["scores"] >= SCORE_MIN
    masks = (out["masks"][keep, 0] > 0.5).cpu().numpy()  # 모델 마스크는 0~1 값이라 0.5에서 자른다
    return masks, out["labels"][keep].cpu().numpy(), out["scores"][keep].cpu().numpy()
