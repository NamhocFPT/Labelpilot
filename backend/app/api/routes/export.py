"""Giai đoạn 4: xuất COCO (4.1) và thống kê cho dashboard (4.2)."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db.models import Annotation, Batch, Event, Image, Object
from app.db.session import get_db

router = APIRouter(tags=["export"])


@router.get("/batches/{batch_id}/export/coco")
def export_coco(batch_id: int, db: Session = Depends(get_db)):
    batch = db.get(Batch, batch_id)
    if batch is None or batch.status not in ("accepted", "exported"):
        raise HTTPException(409, "Chỉ xuất batch đã qua Cổng D")
    # TODO: gom annotation cuối cùng của từng object (hoặc suggestion nếu lane xanh) → build_coco()
    return {"todo": True}


@router.get("/stats/batches/{batch_id}")
def batch_stats(batch_id: int, db: Session = Depends(get_db)):
    """Chỉ số tính từ events/annotations: clicks/object, thời gian, tỷ lệ tự chấp nhận."""
    lanes = dict(db.execute(
        select(Object.lane, func.count()).join(Image, Image.id == Object.image_id)
        .where(Image.batch_id == batch_id).group_by(Object.lane)
    ).all())
    total = sum(lanes.values()) or 1
    clicks = db.scalar(
        select(func.avg(Annotation.clicks)).join(Object, Object.id == Annotation.object_id)
        .join(Image, Image.id == Object.image_id).where(Image.batch_id == batch_id)
    )
    n_events = db.scalar(select(func.count()).select_from(Event))
    return {
        "lanes": lanes,
        "auto_accept_rate": lanes.get("green", 0) / total,
        "avg_clicks_per_object": float(clicks or 0),
        "events_logged": n_events,
        # TODO: mIoU vs ground truth, time saved vs baseline CVAT, tỷ lệ trả lại
    }
