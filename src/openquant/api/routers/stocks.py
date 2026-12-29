"""Stocks: list, detail, prices, indicators."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text

from openquant.api.deps import cache_get, get_db_engine
from openquant.api.schemas import PriceBarOut, StockOut

router = APIRouter(prefix="/stocks", tags=["stocks"])


@router.get("", response_model=list[StockOut])
async def list_stocks(cached=Depends(cache_get)):
    if cached:
        return cached
    engine = get_db_engine()
    with engine.connect() as conn:
        rows = conn.execute(
            text("SELECT symbol, sector, industry FROM analytics_marts.dim_company ORDER BY symbol")
        ).fetchall()
    return [StockOut(symbol=r[0], sector=r[1], industry=r[2]) for r in rows]


@router.get("/{symbol}", response_model=StockOut)
async def get_stock(symbol: str):
    engine = get_db_engine()
    with engine.connect() as conn:
        row = conn.execute(
            text(
                "SELECT symbol, sector, industry FROM analytics_marts.dim_company WHERE symbol = :s"
            ),
            {"s": symbol.upper()},
        ).first()
    if row is None:
        raise HTTPException(status_code=404, detail=f"Symbol {symbol} not found")
    return StockOut(symbol=row[0], sector=row[1], industry=row[2])


@router.get("/{symbol}/prices", response_model=list[PriceBarOut])
async def get_prices(symbol: str, limit: int = 100, cached=Depends(cache_get)):
    if cached:
        return cached
    engine = get_db_engine()
    with engine.connect() as conn:
        rows = conn.execute(
            text(
                "SELECT symbol, trade_date, open, high, low, close, adj_close, volume, ret_1d "
                "FROM analytics_marts.fact_stock_prices WHERE symbol = :s "
                "ORDER BY trade_date DESC LIMIT :l"
            ),
            {"s": symbol.upper(), "l": min(limit, 1000)},
        ).fetchall()
    if not rows:
        raise HTTPException(status_code=404, detail=f"No prices for {symbol}")
    return [
        PriceBarOut(
            symbol=r[0],
            trade_date=r[1],
            open=r[2],
            high=r[3],
            low=r[4],
            close=r[5],
            adj_close=r[6],
            volume=r[7],
            ret_1d=r[8],
        )
        for r in rows
    ]
