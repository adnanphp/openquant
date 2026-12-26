"""CLI: run backtests, portfolio optimization, and risk analytics."""
from __future__ import annotations

import argparse
import json

import pandas as pd
from sqlalchemy import text

from openquant.backtest.engine import run_vectorized_backtest
from openquant.backtest.portfolio import optimize_portfolio
from openquant.backtest.risk import (
    drawdown_analysis,
    historical_var_cvar,
    monte_carlo_simulation,
)
from openquant.backtest.strategies import (
    ma_crossover_signals,
    rsi_signals,
    macd_signals,
)
from openquant.shared.logging import configure_logging, get_logger
from openquant.storage.postgres import get_engine

log = get_logger(__name__)


def load_prices(symbols: list[str]) -> pd.DataFrame:
    engine = get_engine()
    with engine.connect() as conn:
        df = pd.read_sql(
            text(
                "SELECT symbol, trade_date, close FROM analytics_marts.fact_stock_prices "
                "WHERE symbol = ANY(:symbols) ORDER BY trade_date"
            ),
            conn,
            params={"symbols": symbols},
        )
    pivot = df.pivot(index="trade_date", columns="symbol", values="close")
    return pivot


def main() -> int:
    parser = argparse.ArgumentParser(description="OpenQuant backtest CLI")
    parser.add_argument("--symbols", nargs="+", default=["AAPL", "MSFT", "NVDA"])
    parser.add_argument("--strategy", default="ma_crossover",
                        choices=["ma_crossover", "rsi", "macd"])
    parser.add_argument("--optimize", action="store_true")
    args = parser.parse_args()

    configure_logging("INFO")
    prices = load_prices(args.symbols)

    results = {}
    for sym in args.symbols:
        p = prices[sym].dropna()
        if args.strategy == "ma_crossover":
            entries, exits = ma_crossover_signals(p)
        elif args.strategy == "rsi":
            entries, exits = rsi_signals(p)
        else:
            entries, exits = macd_signals(p)

        metrics = run_vectorized_backtest(p, entries, exits)
        results[sym] = metrics

    if args.optimize:
        results["portfolio"] = optimize_portfolio(prices.dropna(), method="max_sharpe")

    print(json.dumps(results, indent=2, default=str))
    return 0


if __name__ == "__main__":
    import sys

    sys.exit(main())
