"""Silver layer: clean, type-normalize and deduplicate Bronze data.

Outputs Parquet back to MinIO under openquant-silver/.
"""

from __future__ import annotations

import io

import polars as pl

from openquant.shared.logging import get_logger
from openquant.storage.minio_client import BRONZE, SILVER, get_minio_client

log = get_logger(__name__)


def _read_bronze(path: str) -> pl.DataFrame:
    client = get_minio_client()
    resp = client.get_object(BRONZE, path)
    try:
        return pl.read_parquet(io.BytesIO(resp.read()))
    finally:
        resp.close()
        resp.release_conn()


def _write_silver(path: str, df: pl.DataFrame) -> None:
    buf = io.BytesIO()
    df.write_parquet(buf)
    client = get_minio_client()
    client.put_object(
        SILVER,
        path,
        io.BytesIO(buf.getvalue()),
        length=len(buf.getvalue()),
        content_type="application/octet-stream",
    )
    log.info("silver_written", path=path, rows=len(df))


def transform_prices_silver() -> pl.DataFrame:
    df = _read_bronze("prices/raw_prices.parquet")
    df = (
        df.with_columns(
            [
                pl.col("trade_date").cast(pl.Date),
                pl.col("symbol").str.to_uppercase().str.strip_chars(),
                pl.col("volume").cast(pl.Int64),
                pl.col("close").cast(pl.Float64),
                pl.col("adj_close").cast(pl.Float64),
                pl.col("open").cast(pl.Float64),
                pl.col("high").cast(pl.Float64),
                pl.col("low").cast(pl.Float64),
            ]
        )
        .filter(pl.col("close").is_not_null())
        .unique(subset=["symbol", "trade_date"], keep="last")
        .sort(["symbol", "trade_date"])
    )
    _write_silver("prices/prices.parquet", df)
    return df


def transform_news_silver() -> pl.DataFrame:
    df = _read_bronze("news/raw_news.parquet")
    df = (
        df.with_columns(
            [
                pl.col("published_at").cast(pl.Datetime("us", "UTC")),
                pl.col("symbol").str.to_uppercase().str.strip_chars(),
            ]
        )
        .filter(pl.col("title").is_not_null())
        .unique(subset=["external_id", "source"], keep="last")
        .sort("published_at")
    )
    _write_silver("news/news.parquet", df)
    return df


def transform_economic_silver() -> pl.DataFrame:
    df = _read_bronze("economic/raw_economic.parquet")
    df = (
        df.with_columns(
            [
                pl.col("observation_date").cast(pl.Date),
                pl.col("value").cast(pl.Float64),
            ]
        )
        .filter(pl.col("value").is_not_null())
        .unique(subset=["series_id", "observation_date"], keep="last")
        .sort(["series_id", "observation_date"])
    )
    _write_silver("economic/economic.parquet", df)
    return df
