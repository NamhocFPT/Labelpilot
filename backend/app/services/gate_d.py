"""Cổng D – Review theo rủi ro + nghiệm thu batch tự động.

Lấy mẫu: đỏ 100%, vàng ~20%, xanh ~5%, gold set ~5% trộn ẩn.
Đạt: IoU ≥ 0.9 (vật nhỏ/bị che ≥ 0.8), đúng lớp, không bỏ sót.
Tỷ lệ lỗi batch tính từ chính các mẫu đã review; vượt ngưỡng → trả cả batch về 3.1.
Vòng tự điều chỉnh: lỗi mask xanh > 5% → siết ngưỡng xanh ở Cổng C.
"""
import random
from dataclasses import dataclass


def should_sample(
    lane: str, is_gold: bool, rates: dict[str, float], rng: random.Random | None = None
) -> bool:
    if is_gold:
        return True
    rng = rng or random.Random()
    return rng.random() < rates.get(lane, 1.0)


def passes(iou: float, category_ok: bool, missed_visible_part: bool, small_or_occluded: bool,
           thr: float = 0.9, thr_small: float = 0.8) -> bool:
    need = thr_small if small_or_occluded else thr
    return iou >= need and category_ok and not missed_visible_part


@dataclass
class BatchVerdict:
    reviewed: int
    failed: int
    error_rate: float
    green_error_rate: float | None
    accept: bool
    tighten_green: bool


def batch_verdict(reviews: list[dict], max_error_rate: float, green_error_max: float = 0.05) -> BatchVerdict:
    """reviews: [{'lane': 'green'|'yellow'|'red', 'passed': bool}, ...]"""
    n = len(reviews)
    failed = sum(not r["passed"] for r in reviews)
    rate = failed / n if n else 0.0
    greens = [r for r in reviews if r["lane"] == "green"]
    g_rate = (sum(not r["passed"] for r in greens) / len(greens)) if greens else None
    return BatchVerdict(
        reviewed=n,
        failed=failed,
        error_rate=rate,
        green_error_rate=g_rate,
        accept=n > 0 and rate <= max_error_rate,
        tighten_green=g_rate is not None and g_rate > green_error_max,
    )
