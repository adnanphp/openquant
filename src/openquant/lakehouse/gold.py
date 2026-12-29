"""Gold layer: analytical Delta tables.

Uses the `deltalake` Python package (Rust-backed, no JVM) with Polars
DataFrames. Delta gives ACID writes, schema enforcement and time travel.
Tables are written locally under data/gold/ (Phase 2 does not need
MinIO-hosted Delta yet; that is a Phase 3 concern).
"""

from __future__ import annotations

import polars as pl

from openquant.lakehouse.silver import transform_prices_silver
from openquant.shared.logging import get_logger

log = get_logger(__name__)

GOLD_DIR = "data/gold"


def build_gold_daily_returns() -> int:
    prices = transform_prices_silver()
    returns = (
        prices.sort(["symbol", "trade_date"])
        .with_columns(
            (pl.col("close") / pl.col("close").shift(1).over("symbol") - 1).alias("ret_1d")
        )
        .drop_nulls(subset=["ret_1d"])
    )
    returns.write_delta(f"{GOLD_DIR}/daily_returns", mode="overwrite")
    log.info("gold_written", table="daily_returns", rows=len(returns))
    return len(returns)


def build_gold_indicators() -> int:
    """Simple moving averages as the first Gold indicator table."""
    prices = transform_prices_silver()
    ind = prices.sort(["symbol", "trade_date"]).with_columns(
        [
            pl.col("close").rolling_mean(window_size=20).over("symbol").alias("sma_20"),
            pl.col("close").rolling_mean(window_size=50).over("symbol").alias("sma_50"),
        ]
    )
    ind.write_delta(f"{GOLD_DIR}/indicators", mode="overwrite")
    log.info("gold_written", table="indicators", rows=len(ind))
    return len(ind)
