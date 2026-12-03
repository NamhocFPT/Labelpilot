import numpy as np

from .types import Box


def iou_xyxy(a: Box, b: Box) -> float:
    ix1, iy1 = max(a.x1, b.x1), max(a.y1, b.y1)
    ix2, iy2 = min(a.x2, b.x2), min(a.y2, b.y2)
    inter = max(0.0, ix2 - ix1) * max(0.0, iy2 - iy1)
    union = a.area + b.area - inter
    return inter / union if union > 0 else 0.0


def nms(boxes: list[Box], iou_thr: float) -> list[Box]:
    """NMS theo từng lớp."""
    keep: list[Box] = []
    for b in sorted(boxes, key=lambda x: x.score, reverse=True):
        if all(k.category != b.category or iou_xyxy(k, b) < iou_thr for k in keep):
            keep.append(b)
    return keep


def mask_bbox(mask: np.ndarray) -> tuple[int, int, int, int] | None:
    ys, xs = np.where(mask)
    if len(xs) == 0:
        return None
    return int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1
