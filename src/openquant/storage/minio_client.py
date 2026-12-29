"""MinIO (S3-compatible) object storage client."""

from __future__ import annotations

from minio import Minio

from openquant.shared.config import get_settings
from openquant.shared.logging import get_logger

log = get_logger(__name__)

BRONZE = "openquant-bronze"
SILVER = "openquant-silver"
GOLD = "openquant-gold"
BUCKETS = (BRONZE, SILVER, GOLD)


def get_minio_client() -> Minio:
    s = get_settings()
    return Minio(
        s.minio_endpoint,
        access_key=s.minio_access_key,
        secret_key=s.minio_secret_key,
        secure=False,
    )


def ensure_buckets() -> None:
    client = get_minio_client()
    for b in BUCKETS:
        if not client.bucket_exists(b):
            client.make_bucket(b)
            log.info("bucket_created", bucket=b)
        else:
            log.info("bucket_exists", bucket=b)
