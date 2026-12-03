from fastapi import APIRouter

from app.core.config import get_constants

router = APIRouter(tags=["health"])


@router.get("/health")
def health() -> dict:
    return {"status": "ok"}


@router.get("/constants")
def constants() -> dict:
    """Frontend lấy danh sách lớp, mã lỗi, ngưỡng từ đây để không lệch với backend."""
    return get_constants()
