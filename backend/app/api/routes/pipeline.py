"""Endpoint cho pipeline GPU (Giai đoạn 2): lấy ảnh cần xử lý, đẩy suggestion sau Cổng C."""
from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.models import Image, Object, Suggestion
from app.db.session import get_db
from app.schemas import SuggestionIn

router = APIRouter(prefix="/pipeline", tags=["pipeline"])


def require_token(x_pipeline_token: str = Header(...)) -> None:
    if x_pipeline_token != get_settings().pipeline_token:
        raise HTTPException(401, "invalid pipeline token")


@router.get("/batches/{batch_id}/images", dependencies=[Depends(require_token)])
def images_to_process(batch_id: int, db: Session = Depends(get_db)):
    rows = db.scalars(select(Image).where(Image.batch_id == batch_id, Image.gate_a_status == "pass")).all()
    return [{"id": i.id, "r2_key": i.r2_key, "time_of_day": i.time_of_day} for i in rows]


@router.post("/suggestions", dependencies=[Depends(require_token)])
def push_suggestions(items: list[SuggestionIn], db: Session = Depends(get_db)):
    for s in items:
        obj = Object(image_id=s.image_id, category=s.category, source=s.source, is_small=s.is_small,
                     lane=s.lane, risk_score=s.risk_score,
                     # xanh: tự chấp nhận, vẫn có thể bị Cổng D lấy mẫu ~5%
                     status="auto_accepted" if s.lane == "green" else "queued")
        db.add(obj)
        db.flush()
        db.add(Suggestion(object_id=obj.id, bbox=s.bbox,
                          mask_rle=s.mask_rle.model_dump() if s.mask_rle else None,
                          det_score=s.det_score, sam_pred_iou=s.sam_pred_iou, box_mask_fit=s.box_mask_fit,
                          auto_fixed=s.auto_fixed, flags=s.flags, shard_id=s.shard_id))
    db.commit()
    return {"inserted": len(items)}
