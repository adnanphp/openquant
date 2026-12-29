"""Trading strategies: MA crossover, RSI, MACD, momentum, mean-reversion, sentiment, ML."""

from __future__ import annotations

import pandas as pd


def ma_crossover_signals(
    prices: pd.Series, fast: int = 20, slow: int = 50
) -> tuple[pd.Series, pd.Series]:
    """Moving average crossover: enter when fast > slow, exit when fast < slow."""
    fast_ma = prices.rolling(fast).mean()
    slow_ma = prices.rolling(slow).mean()
    entries = (fast_ma > slow_ma) & (fast_ma.shift(1) <= slow_ma.shift(1))
    exits = (fast_ma < slow_ma) & (fast_ma.shift(1) >= slow_ma.shift(1))
    return entries.fillna(False).astype(bool), exits.fillna(False).astype(bool)


def rsi_signals(
    prices: pd.Series, period: int = 14, oversold: int = 30, overbought: int = 70
) -> tuple[pd.Series, pd.Series]:
    """RSI strategy: enter when RSI < oversold, exit when RSI > overbought."""
    delta = prices.diff()
    gain = delta.clip(lower=0).rolling(period).mean()
    loss = (-delta.clip(upper=0)).rolling(period).mean()
    rs = gain / loss
    rsi = 100 - 100 / (1 + rs)
    entries = rsi < oversold
    exits = rsi > overbought
    return entries.fillna(False).astype(bool), exits.fillna(False).astype(bool)


def macd_signals(
    prices: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9
) -> tuple[pd.Series, pd.Series]:
    """MACD crossover: enter when MACD > signal, exit when MACD < signal."""
    ema_fast = prices.ewm(span=fast).mean()
    ema_slow = prices.ewm(span=slow).mean()
    macd = ema_fast - ema_slow
    signal_line = macd.ewm(span=signal).mean()
    entries = (macd > signal_line) & (macd.shift(1) <= signal_line.shift(1))
    exits = (macd < signal_line) & (macd.shift(1) >= signal_line.shift(1))
    return entries.fillna(False).astype(bool), exits.fillna(False).astype(bool)


def momentum_signals(
    prices: pd.Series, lookback: int = 20, threshold: float = 0.02
) -> tuple[pd.Series, pd.Series]:
    """Momentum: enter when return over lookback > threshold, exit when < -threshold."""
    ret = prices.pct_change(lookback)
    entries = ret > threshold
    exits = ret < -threshold
    return entries.fillna(False).astype(bool), exits.fillna(False).astype(bool)


def mean_reversion_signals(
    prices: pd.Series, window: int = 20, z_threshold: float = 2.0
) -> tuple[pd.Series, pd.Series]:
    """Mean reversion: enter when price < mean - z*std, exit when price > mean."""
    mean = prices.rolling(window).mean()
    std = prices.rolling(window).std()
    z = (prices - mean) / std
    entries = z < -z_threshold
    exits = z > 0
    return entries.fillna(False).astype(bool), exits.fillna(False).astype(bool)
