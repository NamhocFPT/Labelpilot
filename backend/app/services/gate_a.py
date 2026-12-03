"""Cổng A – Kiểm tra dữ liệu vào (tự động, sau upload, trước AI).

Ảnh đọc được, đúng kích thước · không trùng (hash) · nhãn GT đọc được · tập test tách riêng.
Không đạt: loại ảnh khỏi batch, ghi lý do vào log.
"""
import hashlib
import io
from dataclasses import dataclass

from PIL import Image as PILImage

EXPECTED_SIZE = (1280, 720)  # BDD100K


@dataclass
class GateAResult:
    passed: bool
    reason: str | None
    sha256: str
    width: int = 0
    height: int = 0


def check_image(data: bytes, known_hashes: set[str], split: str, calibration_split: bool) -> GateAResult:
    sha = hashlib.sha256(data).hexdigest()
    try:
        img = PILImage.open(io.BytesIO(data))
        img.verify()
        img = PILImage.open(io.BytesIO(data))
        w, h = img.size
    except Exception:
        return GateAResult(False, "unreadable_image", sha)

    if (w, h) != EXPECTED_SIZE:
        return GateAResult(False, f"wrong_size_{w}x{h}", sha, w, h)
    if sha in known_hashes:
        return GateAResult(False, "duplicate_hash", sha, w, h)
    if split == "test" and calibration_split:
        return GateAResult(False, "test_leak_into_calibration", sha, w, h)
    return GateAResult(True, None, sha, w, h)


def check_gt_label(label: dict, classes: list[str]) -> str | None:
    """Trả về lý do lỗi hoặc None nếu nhãn đọc được."""
    if "category" not in label or label["category"] not in classes:
        return "gt_unknown_category"
    box = label.get("bbox")
    if not box or len(box) != 4 or box[2] <= 0 or box[3] <= 0:
        return "gt_bad_bbox"
    return None
