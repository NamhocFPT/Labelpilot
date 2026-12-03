"""Cổng B – Kiểm tra box (YOLO-World → SAM2), tự động.

Box nằm trong ảnh, kích thước > 0 · đúng 8 lớp · loại box trùng (NMS) ·
object tìm lại không trùng box cũ (IoU < 0.5) · vùng cắt vật nhỏ quy đổi đúng toạ độ.
Không đạt: bỏ box lỗi hoặc trùng; vùng cắt lỗi thì dùng box gốc. Mọi quy tắc ghi cờ riêng.
"""
from dataclasses import dataclass, field

from . import config
from .geometry import iou_xyxy, nms
from .types import Box


@dataclass
class GateBReport:
    kept: list[Box] = field(default_factory=list)
    dropped: list[tuple[Box, str]] = field(default_factory=list)


def run(detected: list[Box], recovered: list[Box], img_w: int, img_h: int) -> GateBReport:
    rep = GateBReport()

    def valid(b: Box) -> str | None:
        if b.category not in config.CLASSES:
            return "bad_class"
        b.x1, b.y1 = max(0.0, b.x1), max(0.0, b.y1)
        b.x2, b.y2 = min(float(img_w), b.x2), min(float(img_h), b.y2)
        if b.x2 <= b.x1 or b.y2 <= b.y1:
            return "empty_or_outside"
        return None

    det_ok = []
    for b in detected:
        (rep.dropped.append((b, r)) if (r := valid(b)) else det_ok.append(b))
    det_ok = _nms_with_log(det_ok, rep)

    rec_ok = []
    for b in recovered:
        if r := valid(b):
            rep.dropped.append((b, r))
        elif any(iou_xyxy(b, d) >= config.RECOVERED_MAX_IOU for d in det_ok):
            rep.dropped.append((b, "recovered_duplicates_detected"))
        else:
            rec_ok.append(b)
    rec_ok = _nms_with_log(rec_ok, rep)

    for b in det_ok + rec_ok:
        if b.crop_xyxy is not None and not _crop_ok(b, img_w, img_h):
            b.crop_xyxy = None
            b.flags.append("crop_invalid_use_original_box")
        rep.kept.append(b)
    return rep


def _nms_with_log(boxes: list[Box], rep: GateBReport) -> list[Box]:
    kept = nms(boxes, config.NMS_IOU)
    ids = {id(k) for k in kept}
    rep.dropped.extend((b, "nms_duplicate") for b in boxes if id(b) not in ids)
    return kept


def _crop_ok(b: Box, w: int, h: int) -> bool:
    x1, y1, x2, y2 = b.crop_xyxy
    inside_img = 0 <= x1 < x2 <= w and 0 <= y1 < y2 <= h
    contains_box = x1 <= b.x1 and y1 <= b.y1 and x2 >= b.x2 and y2 >= b.y2
    return inside_img and contains_box
