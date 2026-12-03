"""2.2 Tìm lại đối tượng bị bỏ sót (Model 1).

Chạy lại với ngưỡng thấp, chia ảnh thành ô (tiling), tăng sáng ảnh đêm · gắn nguồn = recovered.
"""
import numpy as np

from . import config
from .detect import detect
from .types import Box


def gamma(img: np.ndarray, g: float) -> np.ndarray:
    return (255.0 * (img / 255.0) ** g).clip(0, 255).astype(np.uint8)


def tiles(h: int, w: int, grid=config.TILE_GRID, overlap=config.TILE_OVERLAP):
    rows, cols = grid
    th, tw = int(h / rows * (1 + overlap)), int(w / cols * (1 + overlap))
    for r in range(rows):
        for c in range(cols):
            y1 = min(int(r * h / rows), h - th)
            x1 = min(int(c * w / cols), w - tw)
            yield max(0, x1), max(0, y1), min(w, x1 + tw), min(h, y1 + th)


def recover(img: np.ndarray, is_night: bool) -> list[Box]:
    src = gamma(img, config.NIGHT_GAMMA) if is_night else img
    out: list[Box] = []
    for x1, y1, x2, y2 in tiles(*src.shape[:2]):
        for b in detect(src[y1:y2, x1:x2], conf=config.RECOVER_CONF, source="recovered"):
            b.x1, b.x2, b.y1, b.y2 = b.x1 + x1, b.x2 + x1, b.y1 + y1, b.y2 + y1
            if is_night:
                b.flags.append("night_gamma")
            out.append(b)
    return out
