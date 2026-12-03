from pydantic import BaseModel, Field


class BatchCreate(BaseModel):
    name: str
    target_note: str | None = None
    budget_hours: float | None = None


class BatchOut(BatchCreate):
    id: int
    status: str


class MaskRLE(BaseModel):
    size: list[int] = Field(..., min_length=2, max_length=2)  # [height, width]
    counts: str


class AnnotationSubmit(BaseModel):
    object_id: int
    session_id: int
    category: str
    mask_rle: MaskRLE
    clicks: int = 0
    duration_ms: int = 0


class ReviewSubmit(BaseModel):
    object_id: int
    annotation_id: int
    passed: bool
    error_code: str | None = None


class SuggestionIn(BaseModel):
    """Payload pipeline GPU đẩy lên sau Cổng C."""
    image_id: int
    category: str
    source: str
    is_small: bool
    bbox: list[float]
    mask_rle: MaskRLE | None
    det_score: float
    sam_pred_iou: float | None
    box_mask_fit: float | None
    auto_fixed: bool = False
    lane: str
    risk_score: float
    flags: list[str] = []
    shard_id: str | None = None
