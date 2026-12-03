"""Cổng C – Kiểm tra mask và phân luồng (AI → người).

C1 kiểm tra chéo box–mask → C2 tự sinh point sửa mask (chỉ khi C1 lỗi, tối đa 2–3 lần,
chạy lại C1, giữ bản sửa nếu tốt hơn) → C3 gộp 3 tín hiệu thành điểm rủi ro → xanh/vàng/đỏ.
Vật nhỏ và object tìm lại không bao giờ vào luồng xanh.
"""
from collections.abc import Callable

import numpy as np

from . import config
from .geometry import mask_bbox
from .types import Box, MaskResult


# ---------- C1 ----------
def c1_check(mask: np.ndarray, box: Box) -> dict:
    x1, y1, x2, y2 = int(box.x1), int(box.y1), int(np.ceil(box.x2)), int(np.ceil(box.y2))
    total = int(mask.sum())
    if total == 0:
        return {"errors": ["empty"], "fit": 0.0}
    inside = int(mask[y1:y2, x1:x2].sum())
    box_area = max(1, (x2 - x1) * (y2 - y1))
    fill = inside / box_area
    outside = 1 - inside / total
    mb = mask_bbox(mask)
    bbox_iou = _iou_tuple(mb, (x1, y1, x2, y2))
    n_comp = _components(mask)

    errors = []
    if fill < config.C1_MIN_FILL:
        errors.append("low_fill")
    if outside > config.C1_MAX_OUTSIDE:
        errors.append("spill_outside_box")
    if bbox_iou < config.C1_MIN_BBOX_IOU:
        errors.append("bbox_mismatch")
    if n_comp > config.C1_MAX_COMPONENTS:
        errors.append("fragmented")
    fit = float(np.clip(min(bbox_iou, 1 - outside), 0, 1))
    return {"errors": errors, "fit": fit, "fill": fill, "outside": outside, "components": n_comp}


# ---------- C2 ----------
def c2_autofix(res: MaskResult, predict_fn: Callable) -> MaskResult:
    """Click dương vào vùng thiếu, click âm vào vùng tràn; giữ bản sửa nếu tốt hơn."""
    best, best_chk = res, c1_check(res.mask, res.box)
    for _ in range(config.C2_MAX_ROUNDS):
        if not best_chk["errors"] or "empty" in best_chk["errors"]:
            break
        pts, lbl = _suggest_points(best.mask, res.box)
        if not pts:
            break
        mask, iou, _ = predict_fn(res.box, points=np.array(pts), labels=np.array(lbl))
        chk = c1_check(mask, res.box)
        if len(chk["errors"]) < len(best_chk["errors"]) or chk["fit"] > best_chk["fit"]:
            best = MaskResult(box=res.box, mask=mask, sam_pred_iou=iou, auto_fixed=True)
            best_chk = chk
        else:
            break
    return best


def _suggest_points(mask: np.ndarray, box: Box):
    x1, y1, x2, y2 = int(box.x1), int(box.y1), int(np.ceil(box.x2)), int(np.ceil(box.y2))
    pts, lbl = [], []
    inside = np.zeros_like(mask)
    inside[y1:y2, x1:x2] = True
    spill = mask & ~inside
    if spill.any():
        ys, xs = np.where(spill)
        pts.append([float(xs.mean()), float(ys.mean())]); lbl.append(0)  # noqa: E702
    if mask[y1:y2, x1:x2].mean() < config.C1_MIN_FILL:
        pts.append([(x1 + x2) / 2, (y1 + y2) / 2]); lbl.append(1)  # noqa: E702
    return pts, lbl


# ---------- C3 ----------
def c3_route(res: MaskResult, c1: dict, is_night: bool) -> MaskResult:
    sig = {"det_score": res.box.score, "sam_pred_iou": res.sam_pred_iou, "box_mask_fit": c1["fit"]}
    good = {k: sig[k] >= config.C3_GOOD[k] for k in sig}
    risk = 1 - float(np.mean([sig[k] for k in sig]))
    risk += 0.15 * res.box.is_small + 0.1 * is_night + 0.15 * (res.box.source == "recovered")

    if all(good.values()) and not c1["errors"]:
        lane = "green"
    elif sum(good.values()) >= 2:
        lane = "yellow"
    else:
        lane = "red"
    if len(set(good.values())) > 1 and lane == "green":
        lane = "yellow"  # tín hiệu mâu thuẫn → tối thiểu vàng
    if lane == "green" and (res.box.is_small or res.box.source == "recovered"):
        lane = "yellow"  # không bao giờ xanh

    res.lane, res.risk_score, res.signals = lane, round(min(risk, 1.0), 4), {**sig, "c1": c1["errors"]}
    return res


def run(res: MaskResult, predict_fn: Callable, is_night: bool) -> MaskResult:
    c1 = c1_check(res.mask, res.box)
    force_red = "empty" in c1["errors"]
    if c1["errors"] and not force_red:
        fixed = c2_autofix(res, predict_fn)
        if fixed.auto_fixed:
            res, c1 = fixed, c1_check(fixed.mask, fixed.box)
        else:
            force_red = True  # tự sửa không cải thiện → đỏ
    res = c3_route(res, c1, is_night)
    if force_red:
        res.lane = "red"
    return res


def _iou_tuple(a, b) -> float:
    if a is None:
        return 0.0
    ix = max(0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = ix * iy
    ua = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / ua if ua else 0.0


def _components(mask: np.ndarray) -> int:
    """Đếm số mảnh liên thông (4-neighbour) – đủ dùng cho kiểm tra thô."""
    seen = np.zeros_like(mask, dtype=bool)
    h, w = mask.shape
    n = 0
    for y, x in zip(*np.where(mask)):
        if seen[y, x]:
            continue
        n += 1
        stack = [(y, x)]
        seen[y, x] = True
        while stack:
            cy, cx = stack.pop()
            for ny, nx in ((cy + 1, cx), (cy - 1, cx), (cy, cx + 1), (cy, cx - 1)):
                if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not seen[ny, nx]:
                    seen[ny, nx] = True
                    stack.append((ny, nx))
    return n
