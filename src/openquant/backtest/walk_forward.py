"""Walk-forward backtesting: optimize on train window, evaluate on test window.

Manual rolling split (pandas) — no VBT PRO Splitter dependency.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from openquant.backtest.engine import run_vectorized_backtest
from openquant.backtest.strategies import ma_crossover_signals
from openquant.shared.logging import get_logger

log = get_logger(__name__)


def walk_forward_ma_crossover(
    prices: pd.Series,
    fast_windows: list[int],
    slow_windows: list[int],
    n_splits: int = 5,
) -> dict:
    """Walk-forward optimization of MA crossover parameters.

    For each window: pick the (fast, slow) with the best train Sharpe,
    then evaluate that pair on the next (out-of-sample) window.
    """
    n = len(prices)
    window_len = n // (n_splits + 1)
    step = window_len

    fold_results = []
    start = 0
    for fold in range(n_splits):
        train_end = start + window_len
        test_end = train_end + step
        if test_end > n:
            break

        train_prices = prices.iloc[start:train_end]
        test_prices = prices.iloc[train_end:test_end]

        best_sharpe = -np.inf
        best_params = None

        for fast in fast_windows:
            for slow in slow_windows:
                if fast >= slow:
                    continue
                entries, exits = ma_crossover_signals(train_prices, fast, slow)
                metrics = run_vectorized_backtest(train_prices, entries, exits)
                if metrics["sharpe"] > best_sharpe:
                    best_sharpe = metrics["sharpe"]
                    best_params = (fast, slow)

        if best_params:
            entries, exits = ma_crossover_signals(test_prices, *best_params)
            test_metrics = run_vectorized_backtest(test_prices, entries, exits)

            def _as_str(idx_val) -> str:
                # index values may be datetime.date or datetime.datetime
                return str(idx_val.date() if hasattr(idx_val, "date") else idx_val)

            fold_results.append(
                {
                    "fold": fold,
                    "train_start": _as_str(train_prices.index[0]),
                    "train_end": _as_str(train_prices.index[-1]),
                    "test_start": _as_str(test_prices.index[0]),
                    "test_end": _as_str(test_prices.index[-1]),
                    "best_params": best_params,
                    "train_sharpe": round(best_sharpe, 4),
                    "test_sharpe": round(test_metrics["sharpe"], 4),
                    "test_return": round(test_metrics["total_return"], 4),
                }
            )

        start += step

    return {"folds": fold_results, "n_splits": len(fold_results)}
