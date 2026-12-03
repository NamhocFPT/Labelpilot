"""Bảng Postgres theo sơ đồ kiến trúc M26.

images, gt_objects, objects, suggestions, sessions, annotations, events, qa_reviews
(+ batches để admin quản lý lô). Chi tiết: docs/data-model.md
"""
from datetime import datetime

from sqlalchemy import JSON, BigInteger, Boolean, DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Batch(Base):
    __tablename__ = "batches"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200))
    target_note: Mapped[str | None] = mapped_column(Text)  # mục tiêu cải thiện
    budget_hours: Mapped[float | None] = mapped_column(Float)
    # created → ingested → processing → in_review → accepted | returned → exported
    status: Mapped[str] = mapped_column(String(20), default="created")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Image(Base):
    __tablename__ = "images"
    id: Mapped[int] = mapped_column(primary_key=True)
    batch_id: Mapped[int] = mapped_column(ForeignKey("batches.id"), index=True)
    r2_key: Mapped[str] = mapped_column(String(500))
    sha256: Mapped[str] = mapped_column(String(64), index=True)  # Cổng A: chống trùng
    width: Mapped[int] = mapped_column(Integer)
    height: Mapped[int] = mapped_column(Integer)
    time_of_day: Mapped[str | None] = mapped_column(String(20))
    weather: Mapped[str | None] = mapped_column(String(30))
    split: Mapped[str] = mapped_column(String(10))  # train | val | test (test tách riêng)
    gate_a_status: Mapped[str] = mapped_column(String(10), default="pending")  # pass | reject
    gate_a_reason: Mapped[str | None] = mapped_column(Text)
    embedding_r2_key: Mapped[str | None] = mapped_column(String(500))  # SAM2 fp16


class GtObject(Base):
    __tablename__ = "gt_objects"
    id: Mapped[int] = mapped_column(primary_key=True)
    image_id: Mapped[int] = mapped_column(ForeignKey("images.id"), index=True)
    category: Mapped[str] = mapped_column(String(20))
    bbox: Mapped[list] = mapped_column(JSON)  # [x, y, w, h]
    mask_rle: Mapped[dict | None] = mapped_column(JSON)


class Object(Base):
    """Một object cần gán nhãn (do AI tìm hoặc annotator thêm)."""
    __tablename__ = "objects"
    id: Mapped[int] = mapped_column(primary_key=True)
    image_id: Mapped[int] = mapped_column(ForeignKey("images.id"), index=True)
    category: Mapped[str] = mapped_column(String(20))
    source: Mapped[str] = mapped_column(String(10))  # detected | recovered | manual
    is_small: Mapped[bool] = mapped_column(Boolean, default=False)
    lane: Mapped[str | None] = mapped_column(String(10), index=True)  # green | yellow | red
    risk_score: Mapped[float | None] = mapped_column(Float)
    status: Mapped[str] = mapped_column(String(20), default="queued")
    # queued → locked → submitted → accepted | returned
    locked_by: Mapped[str | None] = mapped_column(String(100))
    locked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    is_gold: Mapped[bool] = mapped_column(Boolean, default=False)


class Suggestion(Base):
    """Đầu ra pipeline AI (box YOLO-World + mask SAM2 + tín hiệu Cổng C)."""
    __tablename__ = "suggestions"
    id: Mapped[int] = mapped_column(primary_key=True)
    object_id: Mapped[int] = mapped_column(ForeignKey("objects.id"), index=True)
    bbox: Mapped[list] = mapped_column(JSON)
    mask_rle: Mapped[dict | None] = mapped_column(JSON)
    det_score: Mapped[float] = mapped_column(Float)
    sam_pred_iou: Mapped[float | None] = mapped_column(Float)
    box_mask_fit: Mapped[float | None] = mapped_column(Float)
    auto_fixed: Mapped[bool] = mapped_column(Boolean, default=False)  # C2 đã sửa
    flags: Mapped[list] = mapped_column(JSON, default=list)  # cờ truy vết Cổng B/C
    shard_id: Mapped[str | None] = mapped_column(String(50))


class LabelSession(Base):
    __tablename__ = "sessions"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[str] = mapped_column(String(100), index=True)
    role: Mapped[str] = mapped_column(String(20))  # admin | annotator | reviewer
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    ended_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class Annotation(Base):
    __tablename__ = "annotations"
    id: Mapped[int] = mapped_column(primary_key=True)
    object_id: Mapped[int] = mapped_column(ForeignKey("objects.id"), index=True)
    session_id: Mapped[int] = mapped_column(ForeignKey("sessions.id"))
    category: Mapped[str] = mapped_column(String(20))
    mask_rle: Mapped[dict] = mapped_column(JSON)
    clicks: Mapped[int] = mapped_column(Integer, default=0)
    duration_ms: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Event(Base):
    """Append-only: nguồn tính mọi chỉ số. Không UPDATE/DELETE."""
    __tablename__ = "events"
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    session_id: Mapped[int | None] = mapped_column(ForeignKey("sessions.id"))
    object_id: Mapped[int | None] = mapped_column(ForeignKey("objects.id"), index=True)
    type: Mapped[str] = mapped_column(String(40))  # click_pos, click_neg, box_drag, brush, submit, ...
    payload: Mapped[dict] = mapped_column(JSON, default=dict)
    ts: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class QaReview(Base):
    __tablename__ = "qa_reviews"
    id: Mapped[int] = mapped_column(primary_key=True)
    object_id: Mapped[int] = mapped_column(ForeignKey("objects.id"), index=True)
    annotation_id: Mapped[int] = mapped_column(ForeignKey("annotations.id"))
    reviewer_id: Mapped[str] = mapped_column(String(100))
    lane_at_review: Mapped[str] = mapped_column(String(10))
    passed: Mapped[bool] = mapped_column(Boolean)
    error_code: Mapped[str | None] = mapped_column(String(30))
    iou_vs_gold: Mapped[float | None] = mapped_column(Float)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
