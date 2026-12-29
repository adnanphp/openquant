"""API route tests: backtesting endpoint."""

from __future__ import annotations

import pytest


@pytest.mark.api
def test_backtest_run_aapl(client):
    resp = client.post(
        "/api/v1/backtesting/run",
        json={"strategy": "ma_crossover", "symbols": ["AAPL"], "fast": 20, "slow": 50},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 1
    r = data[0]
    assert r["symbol"] == "AAPL"
    assert "total_return" in r
    assert "sharpe" in r
    assert r["num_trades"] >= 0


@pytest.mark.api
def test_backtest_unknown_strategy(client):
    resp = client.post(
        "/api/v1/backtesting/run",
        json={"strategy": "unknown", "symbols": ["AAPL"], "fast": 20, "slow": 50},
    )
    assert resp.status_code == 400


@pytest.mark.api
def test_backtest_no_valid_symbols(client):
    resp = client.post(
        "/api/v1/backtesting/run",
        json={"strategy": "ma_crossover", "symbols": ["ZZZZ"], "fast": 20, "slow": 50},
    )
    assert resp.status_code == 400
