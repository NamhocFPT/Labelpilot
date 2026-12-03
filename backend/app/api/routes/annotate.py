"""Giai đoạn 3.1: hàng đợi đỏ → vàng, khoá object, nộp mask, ghi events (3.2)."""
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import case, select
from sqlalchemy.orm import Session

from app.core.config import get_constants
from app.db.models import Annotation, Event, Image, Object
from app.db.session import get_db
from app.schemas import AnnotationSubmit
from app.services.submit_validation import validate_submission

router = APIRouter(tags=["annotate"])

LANE_ORDER = case((Object.lane == "red", 0), (Object.lane == "yellow", 1), else_=2)


@router.post("/queue/next")
def next_object(user_id: str, batch_id: int, db: Session = Depends(get_db)):
    """Lấy và khoá object tiếp theo (đỏ trước, rồi vàng)."""
    stmt = (
        select(Object).join(Image, Image.id == Object.image_id)
        .where(Image.batch_id == batch_id, Object.status.in_(["queued", "returned"]))
        .order_by(LANE_ORDER, Object.risk_score.desc().nulls_last())
        .limit(1).with_for_update(skip_locked=True)
    )
    obj = db.scalars(stmt).first()
    if obj is None:
        return {"object": None}
    obj.status, obj.locked_by, obj.locked_at = "locked", user_id, datetime.now(timezone.utc)
    db.commit()
    return {"object": {"id": obj.id, "image_id": obj.image_id, "category": obj.category, "lane": obj.lane}}


@router.post("/annotations")
def submit_annotation(body: AnnotationSubmit, db: Session = Depends(get_db)):
    obj = db.get(Object, body.object_id)
    if obj is None:
        raise HTTPException(404, "object not found")
    img = db.get(Image, obj.image_id)
    errors = validate_submission(body.mask_rle, body.category, (img.height, img.width),
                                 get_constants()["classes"])
    if errors:
        raise HTTPException(422, {"errors": errors})  # chặn nộp ngay
    ann = Annotation(object_id=obj.id, session_id=body.session_id, category=body.category,
                     mask_rle=body.mask_rle.model_dump(), clicks=body.clicks, duration_ms=body.duration_ms)
    obj.status, obj.locked_by = "submitted", None
    db.add(ann)
    db.add(Event(session_id=body.session_id, object_id=obj.id, type="submit",
                 payload={"clicks": body.clicks, "duration_ms": body.duration_ms}))
    db.commit()
    return {"annotation_id": ann.id}


@router.post("/events")
def log_events(events: list[dict], db: Session = Depends(get_db)):
    """Ghi thêm (append-only) các thao tác: click dương/âm, kéo box, bút tô/tẩy..."""
    db.add_all(Event(session_id=e.get("session_id"), object_id=e.get("object_id"),
                     type=e["type"], payload=e.get("payload", {})) for e in events)
    db.commit()
    return {"logged": len(events)}
