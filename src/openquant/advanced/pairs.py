"""Pairs trading via cointegration + spread z-score.

Simplified from the conditional factor model approach: find cointegrated
pairs, trade the spread when the z-score exceeds a threshold.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from statsmodels.tsa.stattools import coint

from openquant.shared.logging import get_logger

log = get_logger(__name__)


def find_cointegrated_pairs(prices: pd.DataFrame, p_threshold: float = 0.05) -> list[dict]:
    """Test all pairs for cointegration. Returns pairs sorted by p-value."""
    symbols = list(prices.columns)
    pairs = []
    for i in range(len(symbols)):
        for j in range(i + 1, len(symbols)):
            s1, s2 = symbols[i], symbols[j]
            series = prices[[s1, s2]].dropna()
            if len(series) < 100:
                continue
            _, pval, _ = coint(series[s1], series[s2])
            if pval < p_threshold:
                pairs.append({"a": s1, "b": s2, "p_value": float(pval)})
    pairs.sort(key=lambda x: x["p_value"])
    log.info("cointegrated_pairs", count=len(pairs))
    return pairs


def spread_zscore(prices: pd.DataFrame, a: str, b: str, window: int = 60) -> pd.Series:
    """Compute the rolling z-score of the log spread between two symbols."""
    spread = np.log(prices[a]) - np.log(prices[b])
    mean = spread.rolling(window).mean()
    std = spread.rolling(window).std()
    return (spread - mean) / std


def pairs_backtest(
    prices: pd.DataFrame,
    a: str,
    b: str,
    entry_z: float = 2.0,
    exit_z: float = 0.5,
    window: int = 60,
) -> dict:
    """Backtest a simple z-score pairs strategy on (a, b)."""
    z = spread_zscore(prices, a, b, window).dropna()
    position = pd.Series(0.0, index=z.index)
    position[z > entry_z] = -1.0  # short spread (short a, long b)
    position[z < -entry_z] = 1.0  # long spread (long a, short b)
    position[z.abs() < exit_z] = 0.0
    position = position.ffill().fillna(0.0)

    # Daily spread returns
    spread_ret = np.log(prices[a] / prices[a].shift(1)) - np.log(prices[b] / prices[b].shift(1))
    strat_ret = position.shift(1) * spread_ret
    strat_ret = strat_ret.dropna()

    sharpe = (
        float(strat_ret.mean() / strat_ret.std() * np.sqrt(252)) if strat_ret.std() > 0 else 0.0
    )
    total = float((1 + strat_ret).prod() - 1)
    return {
        "pair": f"{a}/{b}",
        "total_return": total,
        "sharpe": sharpe,
        "num_days": int(len(strat_ret)),
    }
