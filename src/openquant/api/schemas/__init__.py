"""Pydantic response/request schemas."""

from __future__ import annotations

from datetime import date

from pydantic import BaseModel, ConfigDict


class StockOut(BaseModel):
    symbol: str
    sector: str | None = None
    industry: str | None = None


class PriceBarOut(BaseModel):
    symbol: str
    trade_date: date
    open: float | None
    high: float | None
    low: float | None
    close: float | None
    adj_close: float | None
    volume: int | None
    ret_1d: float | None


class SentimentOut(BaseModel):
    external_id: str
    symbol: str | None
    published_at: str
    label: str
    polarity: float
    confidence: float


class PredictionOut(BaseModel):
    symbol: str
    trade_date: date
    model: str
    prob_up: float | None
    pred_label: int | None


class BacktestRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    strategy: str = "ma_crossover"
    symbols: list[str] = ["AAPL"]
    fast: int = 20
    slow: int = 50


class BacktestResult(BaseModel):
    symbol: str
    total_return: float
    sharpe: float
    max_drawdown: float
    num_trades: int
