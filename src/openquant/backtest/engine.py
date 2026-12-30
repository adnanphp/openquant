"""Backtesting engine with transaction costs, slippage, position sizing.

Uses vectorbt for vectorized backtests (fast parameter sweeps) and
Backtrader for event-driven simulation (stop-loss, take-profit).
"""

# vectorbt's Portfolio stub is incomplete (annualized_return, sharpe_ratio, ...)


from __future__ import annotations

import pandas as pd
import vectorbt as vbt

from openquant.shared.logging import get_logger

log = get_logger(__name__)


def run_vectorized_backtest(
    prices: pd.Series,
    entries: pd.Series,
    exits: pd.Series,
    *,
    fees: float = 0.001,  # 10 bps commission
    slippage: float = 0.0005,  # 5 bps slippage
    initial_cash: float = 100_000,
    size: float = 0.95,  # 95% of capital per trade
    stop_loss: float | None = None,
    take_profit: float | None = None,
) -> dict:
    """Run a vectorized backtest with realistic frictions.

    Returns portfolio metrics: total return, Sharpe, max drawdown, etc.
    """
    pf = vbt.Portfolio.from_signals(
        close=prices,
        entries=entries,
        exits=exits,
        fees=fees,
        slippage=slippage,
        init_cash=initial_cash,
        size=size,
        size_type="percent",
        sl_stop=stop_loss,
        tp_stop=take_profit,
        freq="1D",
    )

    metrics = {
        "total_return": float(pf.total_return()),
        "annual_return": float(pf.annualized_return()),  # type: ignore[attr-defined]
        "sharpe": float(pf.sharpe_ratio()),  # type: ignore[attr-defined]
        "sortino": float(pf.sortino_ratio()),  # type: ignore[attr-defined]
        "max_drawdown": float(pf.max_drawdown()),  # type: ignore[attr-defined]
        "calmar": float(pf.calmar_ratio()),  # type: ignore[attr-defined]
        "volatility": float(pf.annualized_volatility()),  # type: ignore[attr-defined]
        "win_rate": float(pf.trades.win_rate()) if len(pf.trades) > 0 else 0.0,
        "profit_factor": float(pf.trades.profit_factor()) if len(pf.trades) > 0 else 0.0,
        "num_trades": int(len(pf.trades)),
    }
    log.info(
        "backtest_done",
        **{k: round(v, 4) if isinstance(v, float) else v for k, v in metrics.items()},
    )
    return metrics


def run_backtrader_backtest(
    prices: pd.DataFrame,
    strategy_class,
    *,
    cash: float = 100_000,
    commission: float = 0.001,
    slippage: float = 0.0005,
    **strategy_kwargs,
) -> dict:
    """Run an event-driven Backtrader backtest with stop-loss/take-profit."""
    import backtrader as bt

    cerebro = bt.Cerebro()
    cerebro.broker.setcash(cash)
    cerebro.broker.setcommission(commission=commission)
    cerebro.broker.set_slippage_perc(slippage)

    data = bt.feeds.PandasData(dataname=prices)
    cerebro.adddata(data)
    cerebro.addstrategy(strategy_class, **strategy_kwargs)

    cerebro.addanalyzer(bt.analyzers.Returns, _name="returns")
    cerebro.addanalyzer(
        bt.analyzers.SharpeRatio, _name="sharpe", timeframe=bt.TimeFrame.Days, annualize=True
    )
    cerebro.addanalyzer(bt.analyzers.DrawDown, _name="drawdown")
    cerebro.addanalyzer(bt.analyzers.TradeAnalyzer, _name="trades")

    results = cerebro.run()
    strat = results[0]

    final_value = cerebro.broker.getvalue()
    metrics = {
        "initial_cash": cash,
        "final_value": final_value,
        "total_return": (final_value - cash) / cash,
        "sharpe": strat.analyzers.sharpe.get_analysis().get("sharperatio", None),
        "max_drawdown": strat.analyzers.drawdown.get_analysis()["max"]["drawdown"] / 100,
        "num_trades": strat.analyzers.trades.get_analysis().get("total", {}).get("total", 0),
    }
    log.info(
        "backtrader_done",
        **{k: round(v, 4) if isinstance(v, float) else v for k, v in metrics.items()},
    )
    return metrics
