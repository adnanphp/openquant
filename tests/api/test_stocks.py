"""API route tests: stocks, prices, sentiment, analytics."""

from __future__ import annotations

import pytest


@pytest.mark.api
def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


@pytest.mark.api
def test_stocks_list(client):
    resp = client.get("/api/v1/stocks")
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)
    assert len(data) >= 1
    assert "symbol" in data[0]


@pytest.mark.api
def test_stock_detail_known(client):
    resp = client.get("/api/v1/stocks/AAPL")
    assert resp.status_code == 200
    assert resp.json()["symbol"] == "AAPL"


@pytest.mark.api
def test_stock_detail_unknown_404(client):
    resp = client.get("/api/v1/stocks/ZZZZ")
    assert resp.status_code == 404


@pytest.mark.api
def test_prices(client):
    resp = client.get("/api/v1/stocks/AAPL/prices?limit=5")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 5
    assert data[0]["symbol"] == "AAPL"
    assert data[0]["close"] is not None


@pytest.mark.api
def test_sentiment(client):
    resp = client.get("/api/v1/sentiment/AAPL?limit=3")
    assert resp.status_code in (200, 404)  # 404 if no sentiment rows


@pytest.mark.api
def test_market_overview(client):
    resp = client.get("/api/v1/analytics/market-overview")
    assert resp.status_code == 200
    data = resp.json()
    assert "top_movers" in data
    assert "total_price_rows" in data


@pytest.mark.api
def test_auth_required_for_assistant(anon_client):
    """Without the auth override, the assistant endpoint returns 401."""
    resp = anon_client.post(
        "/api/v1/assistant/query",
        json={"question": "test"},
    )
    assert resp.status_code == 401
