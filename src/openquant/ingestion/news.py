"""News connectors: Finnhub company-news + Google News RSS fallback."""
from __future__ import annotations

import hashlib
import xml.etree.ElementTree as ET
from datetime import UTC, date, datetime
from typing import Any, cast

import httpx

from openquant.ingestion.base import BaseConnector, retry_with_backoff
from openquant.ingestion.models import NewsArticle
from openquant.shared.config import get_settings
from openquant.shared.logging import get_logger

log = get_logger(__name__)

FINNHUB_BASE = "https://finnhub.io/api/v1"


class FinnhubNewsConnector(BaseConnector):
    """Finnhub company-news. Free tier: 60 calls/min [citation:1][citation:7]."""

    name = "finnhub_news"

    def fetch(
        self,
        symbols: list[str] | None = None,
        start: date | None = None,
        end: date | None = None,
    ) -> list[dict[str, Any]]:
        if not symbols:
            raise ValueError("symbols is required for news ingestion")
        key = get_settings().finnhub_api_key
        if not key:
            raise ValueError("FINNHUB_API_KEY not set in .env")

        start_s = (start or date(2024, 1, 1)).isoformat()
        end_s = (end or date.today()).isoformat()

        articles: list[dict[str, Any]] = []
        with httpx.Client(timeout=30.0) as client:
            for sym in symbols:
                def _get(s: str = sym) -> list[dict[str, Any]]:
                    r = client.get(
                        f"{FINNHUB_BASE}/company-news",
                        params={"symbol": s, "from": start_s, "to": end_s, "token": key},
                    )
                    r.raise_for_status()
                    return cast(list[dict[str, Any]], r.json())

                try:
                    raw = retry_with_backoff(_get, label=f"finnhub.news.{sym}")
                except Exception as exc:  # noqa: BLE001
                    log.warning("finnhub_news_failed", symbol=sym, error=str(exc))
                    continue

                for item in raw or []:
                    art = NewsArticle(
                        external_id=str(item.get("id", "")),
                        symbol=sym,
                        published_at=datetime.fromtimestamp(
                            int(item.get("datetime", 0)), tz=UTC
                        ),
                        source="finnhub",
                        title=item.get("headline", "") or "(no title)",
                        url=item.get("url"),
                        summary=item.get("summary"),
                        raw_payload=item,
                    )
                    articles.append(art.model_dump(mode="json"))
        return articles


class RssNewsConnector(BaseConnector):
    """Google News RSS fallback — no API key required [citation:3]."""

    name = "rss_news"

    def fetch(
        self,
        symbols: list[str] | None = None,
        start: date | None = None,
        end: date | None = None,
    ) -> list[dict[str, Any]]:
        if not symbols:
            raise ValueError("symbols is required for RSS news ingestion")

        articles: list[dict[str, Any]] = []
        with httpx.Client(timeout=30.0, follow_redirects=True) as client:
            for sym in symbols:
                url = f"https://news.google.com/rss/search?q={sym}+stock&hl=en-US&gl=US&ceid=US:en"

                def _get(u: str = url) -> str:
                    r = client.get(u)
                    r.raise_for_status()
                    return r.text

                try:
                    xml_text = retry_with_backoff(_get, label=f"rss.news.{sym}")
                except Exception as exc:  # noqa: BLE001
                    log.warning("rss_news_failed", symbol=sym, error=str(exc))
                    continue

                try:
                    root = ET.fromstring(xml_text)
                except ET.ParseError as exc:
                    log.warning("rss_parse_failed", symbol=sym, error=str(exc))
                    continue

                for item in root.iter("item"):
                    title = (item.findtext("title") or "").strip()
                    link = (item.findtext("link") or "").strip()
                    pub = (item.findtext("pubDate") or "").strip()
                    if not title:
                        continue
                    published = _parse_rfc2822(pub)
                    if published is None:
                        continue
                    ext_id = hashlib.sha256(f"{sym}:{link}".encode()).hexdigest()[:32]
                    art = NewsArticle(
                        external_id=ext_id,
                        symbol=sym,
                        published_at=published,
                        source="google_rss",
                        title=title,
                        url=link,
                        summary=None,
                        raw_payload={"pubDate": pub},
                    )
                    articles.append(art.model_dump(mode="json"))
        return articles


def _parse_rfc2822(s: str) -> datetime | None:
    if not s:
        return None
    try:
        from email.utils import parsedate_to_datetime

        dt = parsedate_to_datetime(s)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=UTC)
        return dt
    except (TypeError, ValueError):
        return None
