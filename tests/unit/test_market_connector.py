"""Unit tests for YFinanceMarketConnector — no network calls."""

from __future__ import annotations

from datetime import date
from unittest.mock import patch

import pandas as pd
import pytest

from openquant.ingestion.market import YFinanceMarketConnector


def _flat_frame() -> pd.DataFrame:
    """Single-ticker flat frame as returned with multi_level_index=False."""
    idx = pd.to_datetime(["2024-01-02", "2024-01-03"])
    return pd.DataFrame(
        {
            "Open": [100.0, 101.0],
            "High": [102.0, 103.0],
            "Low": [99.0, 100.0],
            "Close": [101.0, 102.0],
            "Adj Close": [100.5, 101.5],
            "Volume": [1000, 2000],
            "Dividends": [0.0, 0.0],
            "Stock Splits": [0.0, 0.0],
        },
        index=idx,
    )


def _multi_frame() -> pd.DataFrame:
    """Multi-ticker frame with (field, ticker) columns."""
    idx = pd.to_datetime(["2024-01-02"])
    cols = pd.MultiIndex.from_product(
        [["Open", "High", "Low", "Close", "Adj Close", "Volume"], ["AAPL", "MSFT"]]
    )
    return pd.DataFrame([[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]], index=idx, columns=cols)


@patch("openquant.ingestion.market.yf.download")
def test_single_ticker_flat_columns(mock_download) -> None:
    mock_download.return_value = _flat_frame()
    c = YFinanceMarketConnector(auto_adjust=False)
    rows = c.fetch(symbols=["AAPL"], start=date(2024, 1, 1), end=date(2024, 1, 5))
    assert len(rows) == 2
    assert rows[0]["symbol"] == "AAPL"
    assert rows[0]["trade_date"] == "2024-01-02"
    assert rows[0]["close"] == "101.0"
    assert rows[0]["adj_close"] == "100.5"
    # auto_adjust must be passed explicitly
    _, kwargs = mock_download.call_args
    assert kwargs["auto_adjust"] is False
    assert kwargs["multi_level_index"] is False


@patch("openquant.ingestion.market.yf.download")
def test_multi_ticker_multiindex_columns(mock_download) -> None:
    mock_download.return_value = _multi_frame()
    c = YFinanceMarketConnector(auto_adjust=False)
    rows = c.fetch(symbols=["AAPL", "MSFT"], start=date(2024, 1, 1))
    assert len(rows) == 2
    symbols = {r["symbol"] for r in rows}
    assert symbols == {"AAPL", "MSFT"}


@patch("openquant.ingestion.market.yf.download")
def test_empty_frame_returns_empty_list(mock_download) -> None:
    mock_download.return_value = pd.DataFrame()
    c = YFinanceMarketConnector()
    rows = c.fetch(symbols=["XXXX"])
    assert rows == []


@patch("openquant.ingestion.market.yf.download")
def test_rate_limit_retries_then_succeeds(mock_download) -> None:
    class YFRateLimitError(Exception):
        pass

    mock_download.side_effect = [YFRateLimitError("Too Many Requests"), _flat_frame()]
    c = YFinanceMarketConnector()
    with patch("openquant.ingestion.base.time.sleep"):  # don't actually sleep
        rows = c.fetch(symbols=["AAPL"], start=date(2024, 1, 1))
    assert len(rows) == 2
    assert mock_download.call_count == 2


def test_symbols_required() -> None:
    c = YFinanceMarketConnector()
    with pytest.raises(ValueError, match="symbols is required"):
        c.fetch(symbols=None)
