"""Tool definitions the assistant can call — direct data access (no HTTP).

The assistant runs inside the FastAPI process. Calling the API over HTTP
from inside the same single-worker process deadlocks (the worker is busy
running the assistant, so it can't serve the nested request). These tools
query Postgres / the Gold marts directly instead.
"""

from __future__ import annotations

from sqlalchemy import text

from openquant.shared.logging import get_logger
from openquant.storage.postgres import get_engine

log = get_logger(__name__)


def get_market_data(symbol: str, limit: int = 5) -> dict:
    """Latest OHLCV price bars for a symbol (from analytics_marts.fact_stock_prices)."""
    engine = get_engine()
    with engine.connect() as conn:
        rows = conn.execute(
            text(
                "SELECT symbol, trade_date, open, high, low, close, adj_close, volume, ret_1d "
                "FROM analytics_marts.fact_stock_prices WHERE symbol = :s "
                "ORDER BY trade_date DESC LIMIT :l"
            ),
            {"s": symbol.upper(), "l": min(limit, 100)},
        ).fetchall()
    return {
        "symbol": symbol.upper(),
        "prices": [
            {
                "symbol": r[0],
                "trade_date": str(r[1]),
                "open": float(r[2]) if r[2] is not None else None,
                "high": float(r[3]) if r[3] is not None else None,
                "low": float(r[4]) if r[4] is not None else None,
                "close": float(r[5]) if r[5] is not None else None,
                "adj_close": float(r[6]) if r[6] is not None else None,
                "volume": int(r[7]) if r[7] is not None else None,
                "ret_1d": float(r[8]) if r[8] is not None else None,
            }
            for r in rows
        ],
    }


def get_sentiment(symbol: str, limit: int = 10) -> dict:
    """Latest FinBERT sentiment scores for a symbol (from public.sentiment_scores)."""
    engine = get_engine()
    with engine.connect() as conn:
        rows = conn.execute(
            text(
                "SELECT external_id, symbol, published_at, label, polarity, confidence "
                "FROM public.sentiment_scores WHERE symbol = :s "
                "ORDER BY published_at DESC LIMIT :l"
            ),
            {"s": symbol.upper(), "l": min(limit, 100)},
        ).fetchall()
    return {
        "symbol": symbol.upper(),
        "sentiment": [
            {
                "external_id": r[0],
                "symbol": r[1],
                "published_at": str(r[2]),
                "label": r[3],
                "polarity": float(r[4]) if r[4] is not None else None,
                "confidence": float(r[5]) if r[5] is not None else None,
            }
            for r in rows
        ],
    }


def run_backtest(symbols: list[str], fast: int = 20, slow: int = 50) -> dict:
    """Run a MA crossover backtest directly (vectorbt, no HTTP)."""
    import pandas as pd

    from openquant.backtest.engine import run_vectorized_backtest
    from openquant.backtest.strategies import ma_crossover_signals

    engine = get_engine()
    results = []
    for sym in symbols:
        with engine.connect() as conn:
            rows = conn.execute(
                text(
                    "SELECT trade_date, close FROM analytics_marts.fact_stock_prices "
                    "WHERE symbol = :s ORDER BY trade_date"
                ),
                {"s": sym.upper()},
            ).fetchall()
        if len(rows) < slow + 10:
            continue
        series = pd.Series(
            [float(r[1]) if r[1] is not None else float("nan") for r in rows],
            index=pd.to_datetime([r[0] for r in rows]),
        ).astype(float)
        entries, exits = ma_crossover_signals(series, fast, slow)
        metrics = run_vectorized_backtest(series, entries, exits)
        results.append(
            {
                "symbol": sym.upper(),
                "total_return": metrics["total_return"],
                "sharpe": metrics["sharpe"],
                "max_drawdown": metrics["max_drawdown"],
                "num_trades": metrics["num_trades"],
            }
        )
    return {"backtest": results}


def get_market_overview() -> dict:
    """Top movers + total price rows (from analytics_marts)."""
    engine = get_engine()
    with engine.connect() as conn:
        top = conn.execute(
            text(
                "SELECT symbol, ret_1d FROM analytics_marts.fact_stock_prices "
                "WHERE trade_date = "
                "(SELECT max(trade_date) FROM analytics_marts.fact_stock_prices) "
                "ORDER BY abs(ret_1d) DESC LIMIT 10"
            )
        ).fetchall()
        total = conn.execute(
            text("SELECT count(*) FROM analytics_marts.fact_stock_prices")
        ).scalar_one()
    return {
        "top_movers": [
            {"symbol": r[0], "ret_1d": float(r[1]) if r[1] is not None else None} for r in top
        ],
        "total_price_rows": int(total),
    }


TOOL_DEFINITIONS = [
    {
        "name": "get_market_data",
        "description": "Get latest OHLCV price bars for a stock symbol.",
        "parameters": {
            "type": "object",
            "properties": {
                "symbol": {"type": "string"},
                "limit": {"type": "integer", "default": 5},
            },
            "required": ["symbol"],
        },
    },
    {
        "name": "get_sentiment",
        "description": "Get latest FinBERT sentiment scores for a stock symbol.",
        "parameters": {
            "type": "object",
            "properties": {
                "symbol": {"type": "string"},
                "limit": {"type": "integer", "default": 10},
            },
            "required": ["symbol"],
        },
    },
    {
        "name": "run_backtest",
        "description": "Run a historical MA crossover backtest for one or more symbols.",
        "parameters": {
            "type": "object",
            "properties": {
                "symbols": {"type": "array", "items": {"type": "string"}},
                "fast": {"type": "integer", "default": 20},
                "slow": {"type": "integer", "default": 50},
            },
            "required": ["symbols"],
        },
    },
    {
        "name": "get_market_overview",
        "description": "Get the market overview: top movers and total price row count.",
        "parameters": {"type": "object", "properties": {}},
    },
]

TOOL_FUNCTIONS = {
    "get_market_data": get_market_data,
    "get_sentiment": get_sentiment,
    "run_backtest": run_backtest,
    "get_market_overview": get_market_overview,
}
