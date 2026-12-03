"""Chia shard để chạy lại được khi Colab/Kaggle mất kết nối.

Mỗi shard ghi file `done` lên R2 (hoặc thư mục local) sau khi đẩy suggestion thành công;
lần chạy sau bỏ qua shard đã xong.
"""
from pathlib import Path

from . import config


def make_shards(image_ids: list[int], size: int = config.SHARD_SIZE) -> dict[str, list[int]]:
    return {f"shard-{i // size:05d}": image_ids[i:i + size] for i in range(0, len(image_ids), size)}


def is_done(shard_id: str, state_dir: Path) -> bool:
    return (state_dir / f"{shard_id}.done").exists()


def mark_done(shard_id: str, state_dir: Path) -> None:
    state_dir.mkdir(parents=True, exist_ok=True)
    (state_dir / f"{shard_id}.done").touch()
