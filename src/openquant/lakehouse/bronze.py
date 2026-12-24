"""Bronze layer: export raw Postgres tables to Parquet in MinIO.

Bronze preserves the original ingested shape — no cleaning, no type
coercion beyond what Polars needs to write Parquet.
"""
from __future__ import annotations

import io

import polars as pl
from sqlalchemy import text

from openquant.shared.logging import get_logger
from openquant.storage.minio_client import BRONZE, get_minio_client
from openquant.storage.postgres import get_engine

log = get_logger(__name__)


def _put_bytes(bucket: str, path: str, data: bytes) -> None:
    client = get_minio_client()
    client.put_object(
        bucket,
        path,
        io.BytesIO(data),
        length=len(data),
        content_type="application/octet-stream",
    )
    log.info("minio_put", bucket=bucket, path=path, bytes=len(data))


def export_raw_prices_to_bronze() -> int:
    engine = get_engine()
    with engine.connect() as conn:
        df = pl.read_database(
            text(
                "SELECT symbol, trade_date, open, high, low, close, adj_close, "
                "volume, source, ingested_at FROM raw_prices"
            ),
            conn,
        )
    buf = io.BytesIO()
    df.write_parquet(buf)
    _put_bytes(BRONZE, "prices/raw_prices.parquet", buf.getvalue())
    return len(df)


def export_raw_news_to_bronze() -> int:
    engine = get_engine()
    with engine.connect() as conn:
        df = pl.read_database(
            text(
                "SELECT external_id, symbol, published_at, source, title, url, "
                "summary, ingested_at FROM raw_news"
            ),
            conn,
        )
    buf = io.BytesIO()
    df.write_parquet(buf)
    _put_bytes(BRONZE, "news/raw_news.parquet", buf.getvalue())
    return len(df)


def export_raw_economic_to_bronze() -> int:
    engine = get_engine()
    with engine.connect() as conn:
        df = pl.read_database(
            text(
                "SELECT series_id, observation_date, value, source, ingested_at "
                "FROM raw_economic"
            ),
            conn,
        )
    buf = io.BytesIO()
    df.write_parquet(buf)
    _put_bytes(BRONZE, "economic/raw_economic.parquet", buf.getvalue())
    return len(df)


def export_raw_fundamentals_to_bronze() -> int:
    engine = get_engine()
    with engine.connect() as conn:
        df = pl.read_database(
            text("SELECT * FROM raw_fundamentals"),
            conn,
        )
    buf = io.BytesIO()
    df.write_parquet(buf)
    _put_bytes(BRONZE, "fundamentals/raw_fundamentals.parquet", buf.getvalue())
    return len(df)
