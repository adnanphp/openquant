"""Pydantic models for ingestion payloads.

Every record crossing a module boundary is validated here.
"""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator


class PriceBar(BaseModel):
    """One daily OHLCV bar for a symbol."""

    symbol: str = Field(min_length=1, max_length=16)
    trade_date: date
    open: Decimal | None = None
    high: Decimal | None = None
    low: Decimal | None = None
    close: Decimal | None = None
    adj_close: Decimal | None = None
    volume: int | None = Field(default=None, ge=0)
    source: str = "yfinance"

    @field_validator("symbol")
    @classmethod
    def upper_symbol(cls, v: str) -> str:
        return v.upper().strip()

    @field_validator("volume")
    @classmethod
    def non_negative_volume(cls, v: int | None) -> int | None:
        if v is not None and v < 0:
            raise ValueError("volume must be >= 0")
        return v


class CorporateAction(BaseModel):
    """Split or dividend event for a symbol."""

    symbol: str = Field(min_length=1, max_length=16)
    action_date: date
    action_type: Literal["split", "dividend"]
    value: Decimal  # split ratio (e.g. 2.0 for 2-for-1) or dividend amount
    source: str = "yfinance"

    @field_validator("symbol")
    @classmethod
    def upper_symbol(cls, v: str) -> str:
        return v.upper().strip()


class IngestionRun(BaseModel):
    """Audit record for one connector execution."""

    connector: str
    started_at: datetime
    finished_at: datetime | None = None
    status: Literal["running", "success", "failed"] = "running"
    rows_ingested: int = 0
    error_message: str | None = None


class NewsArticle(BaseModel):
    """One financial news article from Finnhub or RSS."""

    external_id: str = Field(min_length=1, max_length=128)
    symbol: str | None = Field(default=None, max_length=16)
    published_at: datetime
    source: str = Field(max_length=64)
    title: str = Field(min_length=1)
    url: str | None = None
    summary: str | None = None
    raw_payload: dict[str, Any] = Field(default_factory=dict)

    @field_validator("symbol")
    @classmethod
    def upper_symbol(cls, v: str | None) -> str | None:
        return v.upper().strip() if v else None


class FundamentalSnapshot(BaseModel):
    """Point-in-time fundamental snapshot for one symbol."""

    symbol: str = Field(min_length=1, max_length=16)
    snapshot_date: date
    market_cap: Decimal | None = None
    trailing_pe: Decimal | None = None
    forward_pe: Decimal | None = None
    trailing_eps: Decimal | None = None
    forward_eps: Decimal | None = None
    price_to_book: Decimal | None = None
    price_to_sales: Decimal | None = None
    profit_margin: Decimal | None = None
    operating_margin: Decimal | None = None
    gross_margin: Decimal | None = None
    return_on_equity: Decimal | None = None
    return_on_assets: Decimal | None = None
    debt_to_equity: Decimal | None = None
    total_revenue: Decimal | None = None
    revenue_growth: Decimal | None = None
    ebitda: Decimal | None = None
    total_debt: Decimal | None = None
    total_cash: Decimal | None = None
    free_cashflow: Decimal | None = None
    sector: str | None = None
    industry: str | None = None
    source: str = "yfinance"

    @field_validator("symbol")
    @classmethod
    def upper_symbol(cls, v: str) -> str:
        return v.upper().strip()


class EconomicObservation(BaseModel):
    """One FRED series observation."""

    series_id: str = Field(min_length=1, max_length=32)
    observation_date: date
    value: Decimal | None = None  # FRED uses "." for missing
    source: str = "fred"

    @field_validator("value", mode="before")
    @classmethod
    def parse_fred_value(cls, v: Any) -> Decimal | None:
        if v is None or v == "." or v == "":
            return None
        return Decimal(str(v))
