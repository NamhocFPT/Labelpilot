"""2.4 SAM2 tạo segmentation mask (Model 2).

Prompt bằng box; lấy IoU tự dự đoán; lưu embedding (fp16) lên R2 cho decoder trên trình duyệt.
"""
import numpy as np

from . import config
from .types import Box, MaskResult

_predictor = None


def load_predictor():
    global _predictor
    if _predictor is None:
        from sam2.build_sam import build_sam2
        from sam2.sam2_image_predictor import SAM2ImagePredictor

        _predictor = SAM2ImagePredictor(build_sam2(config.SAM2_CONFIG, config.SAM2_CHECKPOINT))
    return _predictor


def set_image(img: np.ndarray) -> np.ndarray:
    """Tính embedding một lần cho ảnh; trả về embedding fp16 để upload R2."""
    p = load_predictor()
    p.set_image(img)
    return p.get_image_embedding().cpu().numpy().astype(np.float16)


def predict(box: Box, points=None, labels=None, mask_input=None) -> tuple[np.ndarray, float, np.ndarray]:
    masks, ious, logits = load_predictor().predict(
        box=np.array([box.x1, box.y1, box.x2, box.y2]),
        point_coords=points, point_labels=labels, mask_input=mask_input, multimask_output=False,
    )
    return masks[0].astype(bool), float(ious[0]), logits


def segment(box: Box) -> MaskResult:
    # TODO: với box.is_small → set_image trên vùng crop phóng to, rồi map mask về toạ độ gốc
    mask, iou, _ = predict(box)
    return MaskResult(box=box, mask=mask, sam_pred_iou=iou)
