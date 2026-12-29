"""Feature engineering with explicit availability timestamps.

Every feature row carries:
  - symbol
  - trade_date (the prediction date; features use data <= this date)
  - available_at (when the feature's underlying data became knowable)
  - feature values

The target is always y_{t+1}: the next trading day's return direction.
"""

from __future__ import annotations

import io

import polars as pl

from openquant.shared.logging import get_logger
from openquant.storage.minio_client import SILVER, get_minio_client
from openquant.storage.postgres import get_engine

log = get_logger(__name__)


def _read_silver_prices() -> pl.DataFrame:
    client = get_minio_client()
    resp = client.get_object(SILVER, "prices/prices.parquet")
    try:
        return pl.read_parquet(io.BytesIO(resp.read()))
    finally:
        resp.close()
        resp.release_conn()


def build_price_features() -> pl.DataFrame:
    """Returns, volatility, momentum, technical indicators — all available at close."""
    df = _read_silver_prices().sort(["symbol", "trade_date"])

    # Returns (available at close of trade_date)
    df = df.with_columns(
        [
            (pl.col("close") / pl.col("close").shift(1).over("symbol") - 1).alias("ret_1d"),
            (pl.col("close") / pl.col("close").shift(5).over("symbol") - 1).alias("ret_5d"),
            (pl.col("close") / pl.col("close").shift(20).over("symbol") - 1).alias("ret_20d"),
        ]
    )

    # Volatility: rolling std of 1d returns
    df = df.with_columns(
        pl.col("ret_1d").rolling_std(window_size=20).over("symbol").alias("vol_20d")
    )

    # Simple moving averages (available at close)
    df = df.with_columns(
        [
            pl.col("close").rolling_mean(window_size=20).over("symbol").alias("sma_20"),
            pl.col("close").rolling_mean(window_size=50).over("symbol").alias("sma_50"),
        ]
    )

    # RSI (14-period) — approximate with rolling mean of gains/losses
    df = df.with_columns(
        [
            pl.col("ret_1d")
            .clip(lower_bound=0)
            .rolling_mean(window_size=14)
            .over("symbol")
            .alias("avg_gain"),
            (-pl.col("ret_1d").clip(upper_bound=0))
            .rolling_mean(window_size=14)
            .over("symbol")
            .alias("avg_loss"),
        ]
    )
    df = df.with_columns(
        (100 - 100 / (1 + pl.col("avg_gain") / pl.col("avg_loss"))).alias("rsi_14")
    )

    # MACD (12/26 EMA difference) — use rolling mean as EMA proxy
    df = df.with_columns(
        [
            pl.col("close").rolling_mean(window_size=12).over("symbol").alias("ema_12"),
            pl.col("close").rolling_mean(window_size=26).over("symbol").alias("ema_26"),
        ]
    )
    df = df.with_columns((pl.col("ema_12") - pl.col("ema_26")).alias("macd"))

    # Volume z-score
    df = df.with_columns(
        (
            (pl.col("volume") - pl.col("volume").rolling_mean(window_size=20).over("symbol"))
            / pl.col("volume").rolling_std(window_size=20).over("symbol")
        ).alias("volume_zscore")
    )

    # available_at = close of trade_date (end of day)
    df = df.with_columns(
        (pl.col("trade_date").cast(pl.Datetime("us", "UTC")) + pl.duration(hours=21)).alias(
            "available_at"
        )
    )

    # Target: next day's direction (1 = up, 0 = down)
    df = df.with_columns(
        (pl.col("close").shift(-1).over("symbol") > pl.col("close"))
        .cast(pl.Int8)
        .alias("target_up")
    )

    return df


def build_sentiment_features() -> pl.DataFrame:
    """Daily sentiment aggregates per symbol.

    available_at = end of the day the sentiment was computed.
    For sentiment derived from news published during the day, we aggregate
    to daily and make it available at 23:59 UTC.
    """
    engine = get_engine()
    from sqlalchemy import text

    with engine.connect() as conn:
        result = conn.execute(
            text(
                "SELECT symbol, published_at, label, polarity, confidence "
                "FROM sentiment_scores WHERE symbol IS NOT NULL"
            )
        )
        rows = result.fetchall()
        cols = list(result.keys())
    df = pl.DataFrame([dict(zip(cols, r, strict=False)) for r in rows])

    if df.is_empty():
        return pl.DataFrame()

    df = df.with_columns(
        pl.col("published_at").cast(pl.Datetime("us", "UTC")).dt.date().alias("trade_date")
    )

    # Daily aggregates
    agg = df.group_by(["symbol", "trade_date"]).agg(
        [
            pl.col("polarity").mean().alias("sentiment_mean"),
            pl.col("polarity").std().alias("sentiment_std"),
            pl.len().alias("sentiment_count"),
            (pl.col("label") == "positive").mean().alias("sentiment_positive_ratio"),
            (pl.col("label") == "negative").mean().alias("sentiment_negative_ratio"),
        ]
    )

    # available_at = end of trade_date (23:59 UTC)
    agg = agg.with_columns(
        (
            pl.col("trade_date").cast(pl.Datetime("us", "UTC")) + pl.duration(hours=23, minutes=59)
        ).alias("available_at")
    )

    return agg


def build_feature_matrix() -> pl.DataFrame:
    """Join price features + sentiment features. All features available at <= trade_date close."""
    price = build_price_features()
    sent = build_sentiment_features()

    if not sent.is_empty():
        df = price.join(sent, on=["symbol", "trade_date"], how="left")
    else:
        df = price.with_columns(
            [
                pl.lit(None).cast(pl.Float64).alias("sentiment_mean"),
                pl.lit(None).cast(pl.Float64).alias("sentiment_std"),
                pl.lit(0).cast(pl.Int64).alias("sentiment_count"),
                pl.lit(None).cast(pl.Float64).alias("sentiment_positive_ratio"),
                pl.lit(None).cast(pl.Float64).alias("sentiment_negative_ratio"),
            ]
        )

    # Drop rows where target is null (last row per symbol)
    df = df.filter(pl.col("target_up").is_not_null())
    return df


def save_features(df: pl.DataFrame) -> None:
    """Write the feature matrix to Postgres (ml_features table)."""
    from sqlalchemy import (
        BigInteger,
        Column,
        Date,
        DateTime,
        Float,
        MetaData,
        String,
        Table,
    )
    from sqlalchemy.dialects.postgresql import insert

    metadata = MetaData()
    ml_features = Table(
        "ml_features",
        metadata,
        Column("id", BigInteger, primary_key=True, autoincrement=True),
        Column("symbol", String(16), nullable=False),
        Column("trade_date", Date, nullable=False),
        Column("available_at", DateTime(timezone=True), nullable=False),
        Column("ret_1d", Float),
        Column("ret_5d", Float),
        Column("ret_20d", Float),
        Column("vol_20d", Float),
        Column("sma_20", Float),
        Column("sma_50", Float),
        Column("rsi_14", Float),
        Column("macd", Float),
        Column("volume_zscore", Float),
        Column("sentiment_mean", Float),
        Column("sentiment_std", Float),
        Column("sentiment_count", BigInteger),
        Column("sentiment_positive_ratio", Float),
        Column("sentiment_negative_ratio", Float),
        Column("target_up", BigInteger),
    )

    engine = get_engine()
    metadata.create_all(engine)

    cols = [
        "symbol",
        "trade_date",
        "available_at",
        "ret_1d",
        "ret_5d",
        "ret_20d",
        "vol_20d",
        "sma_20",
        "sma_50",
        "rsi_14",
        "macd",
        "volume_zscore",
        "sentiment_mean",
        "sentiment_std",
        "sentiment_count",
        "sentiment_positive_ratio",
        "sentiment_negative_ratio",
        "target_up",
    ]
    # Build plain-python payload: dates as date, datetimes as datetime, numbers as float/int
    payload = []
    for row in df.select(cols).iter_rows(named=True):
        payload.append(
            {
                "symbol": str(row["symbol"]),
                "trade_date": row["trade_date"],
                "available_at": row["available_at"],
                "ret_1d": float(row["ret_1d"]) if row["ret_1d"] is not None else None,
                "ret_5d": float(row["ret_5d"]) if row["ret_5d"] is not None else None,
                "ret_20d": float(row["ret_20d"]) if row["ret_20d"] is not None else None,
                "vol_20d": float(row["vol_20d"]) if row["vol_20d"] is not None else None,
                "sma_20": float(row["sma_20"]) if row["sma_20"] is not None else None,
                "sma_50": float(row["sma_50"]) if row["sma_50"] is not None else None,
                "rsi_14": float(row["rsi_14"]) if row["rsi_14"] is not None else None,
                "macd": float(row["macd"]) if row["macd"] is not None else None,
                "volume_zscore": float(row["volume_zscore"])
                if row["volume_zscore"] is not None
                else None,
                "sentiment_mean": float(row["sentiment_mean"])
                if row["sentiment_mean"] is not None
                else None,
                "sentiment_std": float(row["sentiment_std"])
                if row["sentiment_std"] is not None
                else None,
                "sentiment_count": int(row["sentiment_count"])
                if row["sentiment_count"] is not None
                else None,
                "sentiment_positive_ratio": float(row["sentiment_positive_ratio"])
                if row["sentiment_positive_ratio"] is not None
                else None,
                "sentiment_negative_ratio": float(row["sentiment_negative_ratio"])
                if row["sentiment_negative_ratio"] is not None
                else None,
                "target_up": int(row["target_up"]) if row["target_up"] is not None else None,
            }
        )

    # executemany upsert: pass the Insert and the list of dicts SEPARATELY.
    # Using .values(list) mangles keys (_m0, _m1...) — this is the documented
    # bulk path and avoids the collision.
    stmt = insert(ml_features)
    stmt = stmt.on_conflict_do_update(
        index_elements=["symbol", "trade_date"],
        set_={
            c.name: stmt.excluded[c.name]
            for c in ml_features.columns
            if c.name not in ("id", "symbol", "trade_date")
        },
    )
    with engine.begin() as conn:
        conn.execute(stmt, payload)

    log.info("features_saved", rows=len(payload))


if __name__ == "__main__":
    df = build_feature_matrix()
    print(f"feature matrix: {len(df)} rows, {len(df.columns)} columns")
    print(df.select(["symbol", "trade_date", "available_at", "ret_1d", "target_up"]).head(5))
    save_features(df)
