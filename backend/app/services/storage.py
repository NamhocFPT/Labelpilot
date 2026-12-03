"""Cloudflare R2 (S3-compatible): ảnh, embedding SAM2 (fp16), model ONNX."""
from functools import lru_cache

import boto3

from app.core.config import get_settings


@lru_cache
def r2_client():
    s = get_settings()
    return boto3.client(
        "s3",
        endpoint_url=f"https://{s.r2_account_id}.r2.cloudflarestorage.com",
        aws_access_key_id=s.r2_access_key_id,
        aws_secret_access_key=s.r2_secret_access_key,
        region_name="auto",
    )


def image_key(batch_id: int, sha256: str, ext: str = "jpg") -> str:
    return f"images/{batch_id}/{sha256}.{ext}"


def embedding_key(image_id: int) -> str:
    return f"embeddings/{image_id}.npy"


def put_bytes(key: str, data: bytes, content_type: str) -> None:
    r2_client().put_object(Bucket=get_settings().r2_bucket, Key=key, Body=data, ContentType=content_type)


def presigned_get(key: str, expires: int = 3600) -> str:
    return r2_client().generate_presigned_url(
        "get_object", Params={"Bucket": get_settings().r2_bucket, "Key": key}, ExpiresIn=expires
    )
