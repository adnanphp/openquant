"""Fundamentals connector using yfinance Ticker.info.

Fields pulled match Phase 6 feature engineering needs (P/E, EPS, margins,
debt ratios, revenue growth). Missing fields are stored as NULL — never
fabricated. See ADR-0006 (tech earns its place) and the yfinance reference
for the common field list [citation:4].
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal, InvalidOperation
from typing import Any

import yfinance as yf

from openquant.ingestion.base import BaseConnector, retry_with_backoff
from openquant.ingestion.models import FundamentalSnapshot
from openquant.shared.logging import get_logger

log = get_logger(__name__)

# Field map: yfinance .info key -> FundamentalSnapshot attr
FIELD_MAP: dict[str, str] = {
    "marketCap": "market_cap",
    "trailingPE": "trailing_pe",
    "forwardPE": "forward_pe",
    "trailingEps": "trailing_eps",
    "forwardEps": "forward_eps",
    "priceToBook": "price_to_book",
    "priceToSalesTrailing12Months": "price_to_sales",
    "profitMargins": "profit_margin",
    "operatingMargins": "operating_margin",
    "grossMargins": "gross_margin",
    "returnOnEquity": "return_on_equity",
    "returnOnAssets": "return_on_assets",
    "debtToEquity": "debt_to_equity",
    "totalRevenue": "total_revenue",
    "revenueGrowth": "revenue_growth",
    "ebitda": "ebitda",
    "totalDebt": "total_debt",
    "totalCash": "total_cash",
    "freeCashflow": "free_cashflow",
}


class YFinanceFundamentalsConnector(BaseConnector):
    name = "yfinance_fundamentals"

    def fetch(
        self,
        symbols: list[str] | None = None,
        start: date | None = None,
        end: date | None = None,
    ) -> list[dict[str, Any]]:
        if not symbols:
            raise ValueError("symbols is required for fundamentals ingestion")

        snapshots: list[dict[str, Any]] = []
        today = date.today()
        for sym in symbols:

            def _get(s: str = sym) -> dict[str, Any]:
                return yf.Ticker(s).info or {}

            try:
                info = retry_with_backoff(_get, label=f"yf.info.{sym}")
            except Exception as exc:  # noqa: BLE001
                log.warning("fundamentals_fetch_failed", symbol=sym, error=str(exc))
                continue

            payload: dict[str, Any] = {"symbol": sym, "snapshot_date": today}
            for yf_key, model_attr in FIELD_MAP.items():
                payload[model_attr] = _to_decimal(info.get(yf_key))
            payload["sector"] = info.get("sector")
            payload["industry"] = info.get("industry")
            payload["source"] = "yfinance"

            try:
                snap = FundamentalSnapshot(**payload)
            except Exception as exc:  # noqa: BLE001
                log.warning("fundamentals_validate_failed", symbol=sym, error=str(exc))
                continue
            snapshots.append(snap.model_dump(mode="json"))
        return snapshots


def _to_decimal(v: Any) -> Decimal | None:
    if v is None:
        return None
    try:
        d = Decimal(str(v))
        if d.is_nan():
            return None
        return d
    except (InvalidOperation, ValueError, TypeError):
        return None
