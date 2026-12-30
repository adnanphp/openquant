"""Deterministic fixtures for ML feature-engineering tests."""

from __future__ import annotations

import math
from datetime import date, timedelta

import polars as pl
import pytest


@pytest.fixture
def synthetic_price_data() -> pl.DataFrame:
    """Generate deterministic daily prices for two symbols."""
    rows = []
    start_date = date(2024, 1, 1)

    for symbol, offset in [("AAPL", 0.0), ("MSFT", 15.0)]:
        for i in range(120):
            close = 100.0 + offset + (i * 0.12) + (math.sin(i * 0.35) * 2.0)

            rows.append(
                {
                    "symbol": symbol,
                    "trade_date": start_date + timedelta(days=i),
                    "open": close - 0.3,
                    "high": close + 0.8,
                    "low": close - 0.8,
                    "close": close,
                    "adj_close": close,
                    "volume": 1_000_000 + (i * 1_000),
                }
            )

    return pl.DataFrame(rows)


@pytest.fixture(autouse=True)
def mock_external_feature_sources(
    monkeypatch: pytest.MonkeyPatch,
    synthetic_price_data: pl.DataFrame,
) -> None:
    """Keep ML feature tests independent of MinIO and PostgreSQL."""
    from openquant.ml import features

    monkeypatch.setattr(
        features,
        "_read_silver_prices",
        lambda: synthetic_price_data.clone(),
    )

    monkeypatch.setattr(
        features,
        "build_sentiment_features",
        lambda: pl.DataFrame(),
    )
