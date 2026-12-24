"""Pydantic models for ingestion payloads.

Every record crossing a module boundary is validated here.
"""
from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import Literal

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
