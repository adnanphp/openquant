"""Backtesting: run strategies against the Gold marts."""

from __future__ import annotations

import pandas as pd
from fastapi import APIRouter, HTTPException
from sqlalchemy import text

from openquant.api.deps import get_db_engine
from openquant.api.observability import backtest_runs_total
from openquant.api.schemas import BacktestRequest, BacktestResult
from openquant.backtest.engine import run_vectorized_backtest
from openquant.backtest.strategies import ma_crossover_signals

router = APIRouter(prefix="/backtesting", tags=["backtesting"])


@router.post("/run", response_model=list[BacktestResult])
async def run_backtest(req: BacktestRequest) -> list[BacktestResult]:
    if req.strategy != "ma_crossover":
        raise HTTPException(status_code=400, detail="Only ma_crossover supported in v1")
    engine = get_db_engine()
    results: list[BacktestResult] = []
    for sym in req.symbols:
        with engine.connect() as conn:
            rows = conn.execute(
                text(
                    "SELECT trade_date, close FROM analytics_marts.fact_stock_prices "
                    "WHERE symbol = :s ORDER BY trade_date"
                ),
                {"s": sym.upper()},
            ).fetchall()
        if len(rows) < req.slow + 10:
            continue
        series = pd.Series(
            [float(r[1]) if r[1] is not None else float("nan") for r in rows],
            index=pd.to_datetime([r[0] for r in rows]),
        ).astype(float)
        entries, exits = ma_crossover_signals(series, req.fast, req.slow)
        metrics = run_vectorized_backtest(series, entries, exits)
        results.append(
            BacktestResult(
                symbol=sym.upper(),
                total_return=metrics["total_return"],
                sharpe=metrics["sharpe"],
                max_drawdown=metrics["max_drawdown"],
                num_trades=metrics["num_trades"],
            )
        )
    if not results:
        backtest_runs_total.labels(strategy=req.strategy, status="error").inc()
        raise HTTPException(status_code=400, detail="No valid symbols for backtest")
    backtest_runs_total.labels(strategy=req.strategy, status="success").inc()
    return results
