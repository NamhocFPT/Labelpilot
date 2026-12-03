"""Kiểm tra đầu vào khi annotator nộp mask (không tính là cổng QC).

Mask không rỗng, đúng kích thước ảnh, đúng lớp → lỗi thì chặn nộp ngay.
"""
from pycocotools import mask as mask_utils

from app.schemas import MaskRLE


def validate_submission(
    rle: MaskRLE, category: str, image_hw: tuple[int, int], classes: list[str]
) -> list[str]:
    errors: list[str] = []
    if category not in classes:
        errors.append("invalid_category")
    if tuple(rle.size) != tuple(image_hw):
        errors.append("mask_size_mismatch")
    else:
        area = float(mask_utils.area({"size": rle.size, "counts": rle.counts.encode()}))
        if area <= 0:
            errors.append("empty_mask")
    return errors
