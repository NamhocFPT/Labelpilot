"""Cổng D: review theo rủi ro + nghiệm thu batch tự động."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_constants
from app.db.models import Batch, Image, Object, QaReview
from app.db.session import get_db
from app.schemas import ReviewSubmit
from app.services.gate_d import batch_verdict

router = APIRouter(prefix="/reviews", tags=["review"])

MAX_BATCH_ERROR_RATE = 0.05  # khởi đầu, chỉnh theo số liệu thực tế


@router.post("")
def submit_review(body: ReviewSubmit, reviewer_id: str, db: Session = Depends(get_db)):
    codes = get_constants()["review_error_codes"]
    if not body.passed and body.error_code not in codes:
        raise HTTPException(422, f"error_code phải thuộc {list(codes)}")
    obj = db.get(Object, body.object_id)
    db.add(QaReview(object_id=obj.id, annotation_id=body.annotation_id, reviewer_id=reviewer_id,
                    lane_at_review=obj.lane or "red", passed=body.passed, error_code=body.error_code))
    obj.status = "accepted" if body.passed else "returned"  # trả về 3.1 kèm mã lỗi
    db.commit()
    return {"ok": True}


@router.post("/batches/{batch_id}/verdict")
def batch_acceptance(batch_id: int, db: Session = Depends(get_db)):
    rows = db.execute(
        select(QaReview.lane_at_review, QaReview.passed)
        .join(Object, Object.id == QaReview.object_id)
        .join(Image, Image.id == Object.image_id)
        .where(Image.batch_id == batch_id)
    ).all()
    v = batch_verdict([{"lane": lane, "passed": p} for lane, p in rows], MAX_BATCH_ERROR_RATE)
    batch = db.get(Batch, batch_id)
    batch.status = "accepted" if v.accept else "returned"
    db.commit()
    # TODO: v.tighten_green → cập nhật ngưỡng xanh cho Cổng C (vòng tự điều chỉnh)
    return v.__dict__
