"""Shared fixtures for API tests: isolated database fixtures and test clients."""

from __future__ import annotations

from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from openquant.api.auth import get_current_user
from openquant.api.main import app
from openquant.storage.postgres import get_engine


def _override_user() -> dict:
    """Bypass JWT auth for authenticated API tests."""
    return {
        "id": 1,
        "username": "testuser",
        "email": "test@example.com",
        "role": "user",
        "is_active": True,
    }


@pytest.fixture(scope="session")
def api_test_database():
    """Create deterministic database objects required by API route tests."""
    engine = get_engine()

    with engine.begin() as conn:
        conn.execute(text("CREATE SCHEMA IF NOT EXISTS analytics_marts"))

        conn.execute(
            text(
                """
                CREATE TABLE IF NOT EXISTS analytics_marts.dim_company (
                    symbol VARCHAR(16) PRIMARY KEY,
                    sector VARCHAR(64),
                    industry VARCHAR(128)
                )
                """
            )
        )

        conn.execute(
            text(
                """
                CREATE TABLE IF NOT EXISTS analytics_marts.fact_stock_prices (
                    symbol VARCHAR(16) NOT NULL,
                    trade_date DATE NOT NULL,
                    open NUMERIC(18, 6),
                    high NUMERIC(18, 6),
                    low NUMERIC(18, 6),
                    close NUMERIC(18, 6),
                    adj_close NUMERIC(18, 6),
                    volume BIGINT,
                    ret_1d NUMERIC(18, 8),
                    PRIMARY KEY (symbol, trade_date)
                )
                """
            )
        )

        conn.execute(
            text(
                """
                CREATE TABLE IF NOT EXISTS public.sentiment_scores (
                    id BIGSERIAL PRIMARY KEY,
                    external_id VARCHAR(128) NOT NULL UNIQUE,
                    symbol VARCHAR(16),
                    published_at TIMESTAMPTZ NOT NULL,
                    source VARCHAR(64) NOT NULL,
                    title TEXT NOT NULL,
                    label VARCHAR(16) NOT NULL,
                    polarity DOUBLE PRECISION NOT NULL,
                    positive DOUBLE PRECISION NOT NULL,
                    negative DOUBLE PRECISION NOT NULL,
                    neutral DOUBLE PRECISION NOT NULL,
                    confidence DOUBLE PRECISION NOT NULL,
                    tickers TEXT,
                    entities TEXT
                )
                """
            )
        )

        conn.execute(
            text(
                """
                INSERT INTO analytics_marts.dim_company
                    (symbol, sector, industry)
                VALUES ('AAPL', 'Technology', 'Consumer Electronics')
                ON CONFLICT (symbol) DO UPDATE SET
                    sector = EXCLUDED.sector,
                    industry = EXCLUDED.industry
                """
            )
        )

        # 80 deterministic daily observations: enough for the 50-day
        # moving-average strategy plus its required 10-row buffer.
        start = date(2024, 1, 1)
        prices = []

        for i in range(80):
            close = 100.0 + i * 0.5 + (i % 7) * 0.2
            prices.append(
                {
                    "symbol": "AAPL",
                    "trade_date": start + timedelta(days=i),
                    "open": close - 0.5,
                    "high": close + 1.0,
                    "low": close - 1.0,
                    "close": close,
                    "adj_close": close,
                    "volume": 1_000_000 + i,
                    "ret_1d": 0.005,
                }
            )

        conn.execute(
            text(
                """
                INSERT INTO analytics_marts.fact_stock_prices (
                    symbol, trade_date, open, high, low, close,
                    adj_close, volume, ret_1d
                )
                VALUES (
                    :symbol, :trade_date, :open, :high, :low, :close,
                    :adj_close, :volume, :ret_1d
                )
                ON CONFLICT (symbol, trade_date) DO UPDATE SET
                    open = EXCLUDED.open,
                    high = EXCLUDED.high,
                    low = EXCLUDED.low,
                    close = EXCLUDED.close,
                    adj_close = EXCLUDED.adj_close,
                    volume = EXCLUDED.volume,
                    ret_1d = EXCLUDED.ret_1d
                """
            ),
            prices,
        )

    yield

    engine.dispose()


@pytest.fixture(scope="session")
def client(api_test_database) -> TestClient:
    """Authenticated API client."""
    previous = app.dependency_overrides.get(get_current_user)
    app.dependency_overrides[get_current_user] = _override_user

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        if previous is None:
            app.dependency_overrides.pop(get_current_user, None)
        else:
            app.dependency_overrides[get_current_user] = previous


@pytest.fixture
def anon_client(api_test_database) -> TestClient:
    """API client without the authenticated-user dependency override."""
    previous = app.dependency_overrides.pop(get_current_user, None)

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        if previous is not None:
            app.dependency_overrides[get_current_user] = previous
