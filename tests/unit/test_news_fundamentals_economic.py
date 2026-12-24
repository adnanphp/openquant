"""Mocked tests for news, fundamentals, economic connectors."""
from __future__ import annotations

from datetime import date, datetime, UTC
from unittest.mock import MagicMock, patch

import pytest

from openquant.ingestion.economic import FredEconomicConnector
from openquant.ingestion.news import FinnhubNewsConnector, RssNewsConnector


def test_finnhub_requires_key(monkeypatch) -> None:
    monkeypatch.setenv("FINNHUB_API_KEY", "")
    # Settings is cached; clear so the empty key is picked up
    from openquant.shared.config import get_settings
    get_settings.cache_clear()
    c = FinnhubNewsConnector()
    with pytest.raises(ValueError, match="FINNHUB_API_KEY"):
        c.fetch(symbols=["AAPL"])


def test_fred_requires_key(monkeypatch) -> None:
    monkeypatch.setenv("FRED_API_KEY", "")
    from openquant.shared.config import get_settings
    get_settings.cache_clear()
    c = FredEconomicConnector()
    with pytest.raises(ValueError, match="FRED_API_KEY"):
        c.fetch(start=date(2024, 1, 1))


def test_finnhub_parses_articles(monkeypatch) -> None:
    monkeypatch.setenv("FINNHUB_API_KEY", "test-key")
    from openquant.shared.config import get_settings
    get_settings.cache_clear()

    fake_payload = [
        {
            "id": 12345,
            "datetime": int(datetime(2024, 6, 1, 12, 0, tzinfo=UTC).timestamp()),
            "headline": "Apple announces something",
            "url": "https://example.com/a",
            "summary": "Summary text",
            "related": "AAPL",
        }
    ]

    class FakeResp:
        def raise_for_status(self) -> None: ...
        def json(self):
            return fake_payload

    with patch("openquant.ingestion.news.httpx.Client") as mock_client:
        mock_client.return_value.__enter__.return_value.get.return_value = FakeResp()
        c = FinnhubNewsConnector()
        rows = c.fetch(symbols=["AAPL"], start=date(2024, 1, 1), end=date(2024, 12, 31))

    assert len(rows) == 1
    assert rows[0]["external_id"] == "12345"
    assert rows[0]["symbol"] == "AAPL"
    assert rows[0]["source"] == "finnhub"


def test_rss_parses_items(monkeypatch) -> None:
    rss = """<?xml version="1.0"?>
    <rss version="2.0"><channel>
      <item>
        <title>Apple stock rises</title>
        <link>https://example.com/news1</link>
        <pubDate>Mon, 01 Jan 2024 12:00:00 GMT</pubDate>
      </item>
    </channel></rss>"""

    class FakeResp:
        text = rss
        def raise_for_status(self) -> None: ...

    with patch("openquant.ingestion.news.httpx.Client") as mock_client:
        mock_client.return_value.__enter__.return_value.get.return_value = FakeResp()
        c = RssNewsConnector()
        rows = c.fetch(symbols=["AAPL"])

    assert len(rows) == 1
    assert rows[0]["title"] == "Apple stock rises"
    assert rows[0]["source"] == "google_rss"


def test_fred_parses_observations(monkeypatch) -> None:
    monkeypatch.setenv("FRED_API_KEY", "test-key")
    from openquant.shared.config import get_settings
    get_settings.cache_clear()

    fake = {
        "observations": [
            {"date": "2024-01-02", "value": "3.95"},
            {"date": "2024-01-03", "value": "."},  # missing
        ]
    }

    class FakeResp:
        def raise_for_status(self) -> None: ...
        def json(self):
            return fake

    with patch("openquant.ingestion.economic.httpx.Client") as mock_client:
        mock_client.return_value.__enter__.return_value.get.return_value = FakeResp()
        c = FredEconomicConnector(series_ids=["DGS10"])
        rows = c.fetch(start=date(2024, 1, 1))

    assert len(rows) == 2
    assert rows[0]["value"] == "3.95"
    assert rows[1]["value"] is None  # "." -> None


def test_fundamentals_handles_missing_fields(monkeypatch) -> None:
    from openquant.ingestion.fundamentals import YFinanceFundamentalsConnector

    class FakeTicker:
        info = {
            "marketCap": 1000000000,
            "trailingPE": 25.5,
            "sector": "Technology",
            # everything else missing
        }

    with patch("openquant.ingestion.fundamentals.yf.Ticker", return_value=FakeTicker()):
        c = YFinanceFundamentalsConnector()
        rows = c.fetch(symbols=["AAPL"])

    assert len(rows) == 1
    assert rows[0]["symbol"] == "AAPL"
    assert rows[0]["market_cap"] == "1000000000"
    assert rows[0]["trailing_pe"] == "25.5"
    assert rows[0]["forward_pe"] is None
    assert rows[0]["sector"] == "Technology"
