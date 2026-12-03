"""2.1 YOLO-World phát hiện đối tượng (Model 1).

Prompt bằng tên lớp BDD100K; lớp rider suy ra bằng luật (người chồng lên xe đạp/xe máy).
"""
from . import config
from .geometry import iou_xyxy
from .types import Box

_model = None


def load_model():
    global _model
    if _model is None:
        from ultralytics import YOLOWorld  # import muộn: chỉ cần trên GPU

        _model = YOLOWorld(config.YOLO_WORLD_WEIGHTS)
        _model.set_classes(config.DET_PROMPTS)
    return _model


def detect(image, conf: float = config.DET_CONF, source: str = "detected") -> list[Box]:
    res = load_model().predict(image, conf=conf, verbose=False)[0]
    boxes = []
    for xyxy, c, s in zip(res.boxes.xyxy.tolist(), res.boxes.cls.tolist(), res.boxes.conf.tolist()):
        name = config.DET_PROMPTS[int(c)]
        boxes.append(Box(*xyxy, category="pedestrian" if name == "person" else name,
                         score=float(s), source=source))
    return infer_riders(boxes)


def infer_riders(boxes: list[Box], overlap_thr: float = 0.3) -> list[Box]:
    """Người chồng lên xe đạp/xe máy → rider."""
    bikes = [b for b in boxes if b.category in ("bicycle", "motorcycle")]
    for b in boxes:
        if b.category == "pedestrian" and any(iou_xyxy(b, k) > overlap_thr for k in bikes):
            b.category = "rider"
            b.flags.append("rider_by_rule")
    return boxes
