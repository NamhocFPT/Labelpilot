"""2.3 Phân loại và xử lý vật thể nhỏ.

Diện tích < 32×32 px: gắn cờ, cắt vùng quanh box, phóng to trước khi đưa vào SAM2.
"""
from . import config
from .types import Box


def mark_small(boxes: list[Box], img_w: int, img_h: int) -> list[Box]:
    for b in boxes:
        if b.area < config.SMALL_AREA:
            b.is_small = True
            b.crop_xyxy = crop_around(b, img_w, img_h)
    return boxes


def crop_around(b: Box, img_w: int, img_h: int, scale: float = config.SMALL_CROP_SCALE):
    cx, cy = (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2
    side = max(b.x2 - b.x1, b.y2 - b.y1, 8) * scale
    x1, y1 = int(max(0, cx - side / 2)), int(max(0, cy - side / 2))
    x2, y2 = int(min(img_w, cx + side / 2)), int(min(img_h, cy + side / 2))
    return x1, y1, x2, y2


def to_crop_coords(b: Box) -> tuple[float, float, float, float]:
    cx1, cy1, _, _ = b.crop_xyxy
    return b.x1 - cx1, b.y1 - cy1, b.x2 - cx1, b.y2 - cy1
