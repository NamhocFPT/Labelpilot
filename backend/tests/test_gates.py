import io

import numpy as np
from PIL import Image
from pycocotools import mask as mask_utils

from app.schemas import MaskRLE
from app.services import gate_a, gate_d
from app.services.submit_validation import validate_submission

CLASSES = ["pedestrian", "rider", "car", "truck", "bus", "train", "motorcycle", "bicycle"]


def _jpeg(w=1280, h=720) -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", (w, h)).save(buf, format="JPEG")
    return buf.getvalue()


def _rle(h, w, fill=True) -> MaskRLE:
    m = np.zeros((h, w), dtype=np.uint8, order="F")
    if fill:
        m[10:20, 10:20] = 1
    r = mask_utils.encode(m)
    return MaskRLE(size=list(r["size"]), counts=r["counts"].decode())


def test_gate_a_pass_and_duplicate():
    data = _jpeg()
    ok = gate_a.check_image(data, set(), "train", False)
    assert ok.passed
    dup = gate_a.check_image(data, {ok.sha256}, "train", False)
    assert dup.reason == "duplicate_hash"


def test_gate_a_wrong_size_and_unreadable():
    assert gate_a.check_image(_jpeg(640, 480), set(), "train", False).reason.startswith("wrong_size")
    assert gate_a.check_image(b"not-an-image", set(), "train", False).reason == "unreadable_image"


def test_gate_a_test_leak():
    assert gate_a.check_image(_jpeg(), set(), "test", True).reason == "test_leak_into_calibration"


def test_submit_validation():
    assert validate_submission(_rle(720, 1280), "car", (720, 1280), CLASSES) == []
    assert "empty_mask" in validate_submission(_rle(720, 1280, False), "car", (720, 1280), CLASSES)
    assert "mask_size_mismatch" in validate_submission(_rle(100, 100), "car", (720, 1280), CLASSES)
    assert "invalid_category" in validate_submission(_rle(720, 1280), "dog", (720, 1280), CLASSES)


def test_gate_d_pass_rules():
    assert gate_d.passes(0.92, True, False, small_or_occluded=False)
    assert not gate_d.passes(0.85, True, False, small_or_occluded=False)
    assert gate_d.passes(0.85, True, False, small_or_occluded=True)


def test_gate_d_batch_verdict_tightens_green():
    reviews = [{"lane": "green", "passed": True}] * 9 + [{"lane": "green", "passed": False}]
    v = gate_d.batch_verdict(reviews, max_error_rate=0.2)
    assert v.accept and v.tighten_green
