import numpy as np

from m26_pipeline import gate_b, gate_c
from m26_pipeline.detect import infer_riders
from m26_pipeline.small_objects import mark_small
from m26_pipeline.types import Box, MaskResult

W, H = 200, 100


def box(x1, y1, x2, y2, cat="car", score=0.9, source="detected"):
    return Box(x1, y1, x2, y2, category=cat, score=score, source=source)


def test_rider_rule():
    out = infer_riders([box(10, 10, 30, 50, "pedestrian"), box(8, 30, 32, 60, "motorcycle")])
    assert out[0].category == "rider"


def test_gate_b_drops_bad_dup_and_overlapping_recovered():
    det = [box(10, 10, 50, 50), box(12, 12, 50, 50, score=0.5), box(0, 0, 0, 10), box(1, 1, 5, 5, "dog")]
    rec = [box(11, 11, 50, 50, source="recovered"), box(120, 20, 160, 60, source="recovered")]
    rep = gate_b.run(det, rec, W, H)
    reasons = sorted(r for _, r in rep.dropped)
    assert reasons == ["bad_class", "empty_or_outside", "nms_duplicate", "recovered_duplicates_detected"]
    assert len(rep.kept) == 2


def test_gate_b_clips_box_and_falls_back_on_bad_crop():
    b = box(-5, 10, 30, 40)
    b.crop_xyxy = (50, 50, 60, 60)  # không chứa box
    rep = gate_b.run([b], [], W, H)
    k = rep.kept[0]
    assert k.x1 == 0 and k.crop_xyxy is None and "crop_invalid_use_original_box" in k.flags


def test_small_flag():
    b = box(10, 10, 20, 20)
    mark_small([b], W, H)
    assert b.is_small and b.crop_xyxy is not None


def _mask(x1, y1, x2, y2):
    m = np.zeros((H, W), dtype=bool)
    m[y1:y2, x1:x2] = True
    return m


def _no_predict(*a, **k):
    raise AssertionError("không được gọi C2 khi C1 đạt")


def test_gate_c_green_when_all_good():
    b = box(10, 10, 50, 50)
    res = gate_c.run(MaskResult(b, _mask(12, 12, 49, 49), 0.95), _no_predict, is_night=False)
    assert res.lane == "green"


def test_gate_c_recovered_never_green():
    b = box(10, 10, 50, 50, source="recovered")
    res = gate_c.run(MaskResult(b, _mask(12, 12, 49, 49), 0.95), _no_predict, is_night=False)
    assert res.lane == "yellow"


def test_gate_c_empty_mask_red():
    b = box(10, 10, 50, 50)
    res = gate_c.run(MaskResult(b, np.zeros((H, W), bool), 0.9), _no_predict, is_night=False)
    assert res.lane == "red"


def test_gate_c_autofix_keeps_better_mask():
    b = box(10, 10, 50, 50)
    spilled = _mask(10, 10, 90, 50)  # tràn ra ngoài box

    def predict(box_, points=None, labels=None, mask_input=None):
        return _mask(11, 11, 50, 50), 0.93, None

    res = gate_c.run(MaskResult(b, spilled, 0.9), predict, is_night=False)
    assert res.auto_fixed and res.lane == "green"


def test_gate_c_autofix_no_gain_goes_red():
    b = box(10, 10, 50, 50)
    spilled = _mask(10, 10, 90, 50)

    def predict(box_, points=None, labels=None, mask_input=None):
        return spilled, 0.9, None

    res = gate_c.run(MaskResult(b, spilled, 0.9), predict, is_night=False)
    assert res.lane == "red"
