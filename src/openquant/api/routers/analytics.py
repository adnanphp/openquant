"""Analytics: market overview aggregates."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import text

from openquant.api.deps import cache_get, get_db_engine

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/market-overview")
async def market_overview(cached=Depends(cache_get)):
    if cached:
        return cached
    engine = get_db_engine()
    with engine.connect() as conn:
        top_movers = conn.execute(
            text(
                "SELECT symbol, ret_1d FROM analytics_marts.fact_stock_prices "
                "WHERE trade_date = (SELECT max(trade_date) FROM analytics_marts.fact_stock_prices) "
                "ORDER BY abs(ret_1d) DESC LIMIT 10"
            )
        ).fetchall()
        total_rows = conn.execute(
            text("SELECT count(*) FROM analytics_marts.fact_stock_prices")
        ).scalar_one()
    return {
        "top_movers": [
            {"symbol": r[0], "ret_1d": float(r[1]) if r[1] else None} for r in top_movers
        ],
        "total_price_rows": int(total_rows),
    }
