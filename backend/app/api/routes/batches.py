"""Giai đoạn 1: admin tạo batch (1.1), upload ảnh BDD100K (1.2) → Cổng A."""
from fastapi import APIRouter, Depends, File, Form, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Batch, Image
from app.db.session import get_db
from app.schemas import BatchCreate, BatchOut
from app.services import gate_a, storage

router = APIRouter(prefix="/batches", tags=["batches"])


@router.post("", response_model=BatchOut)
def create_batch(body: BatchCreate, db: Session = Depends(get_db)):
    batch = Batch(**body.model_dump())
    db.add(batch)
    db.commit()
    return BatchOut(id=batch.id, status=batch.status, **body.model_dump())


@router.get("", response_model=list[BatchOut])
def list_batches(db: Session = Depends(get_db)):
    rows = db.scalars(select(Batch).order_by(Batch.id.desc())).all()
    return [BatchOut(id=b.id, name=b.name, target_note=b.target_note,
                     budget_hours=b.budget_hours, status=b.status) for b in rows]


@router.post("/{batch_id}/images")
async def upload_images(
    batch_id: int,
    split: str = Form("train"),
    time_of_day: str | None = Form(None),
    weather: str | None = Form(None),
    files: list[UploadFile] = File(...),
    db: Session = Depends(get_db),
):
    known = set(db.scalars(select(Image.sha256)).all())
    report = {"accepted": 0, "rejected": []}
    for f in files:
        data = await f.read()
        res = gate_a.check_image(data, known, split, calibration_split=False)
        img = Image(batch_id=batch_id, r2_key="", sha256=res.sha256, width=res.width, height=res.height,
                    split=split, time_of_day=time_of_day, weather=weather,
                    gate_a_status="pass" if res.passed else "reject", gate_a_reason=res.reason)
        if res.passed:
            img.r2_key = storage.image_key(batch_id, res.sha256)
            storage.put_bytes(img.r2_key, data, f.content_type or "image/jpeg")
            known.add(res.sha256)
            report["accepted"] += 1
        else:
            report["rejected"].append({"file": f.filename, "reason": res.reason})
        db.add(img)
    db.commit()
    # TODO: nạp ground truth vào gt_objects (gate_a.check_gt_label)
    return report
