from dataclasses import dataclass, field

import numpy as np


@dataclass
class Box:
    """Box định dạng xyxy theo toạ độ ảnh gốc."""
    x1: float
    y1: float
    x2: float
    y2: float
    category: str
    score: float
    source: str = "detected"         # detected | recovered
    is_small: bool = False
    crop_xyxy: tuple[int, int, int, int] | None = None  # vùng cắt phóng to cho vật nhỏ
    flags: list[str] = field(default_factory=list)

    @property
    def area(self) -> float:
        return max(0.0, self.x2 - self.x1) * max(0.0, self.y2 - self.y1)


@dataclass
class MaskResult:
    box: Box
    mask: np.ndarray                 # bool HxW
    sam_pred_iou: float
    auto_fixed: bool = False
    lane: str | None = None
    risk_score: float | None = None
    signals: dict = field(default_factory=dict)
