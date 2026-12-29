# Quantitative Research

## Backtesting (Phase 7)
- vectorbt (vectorized) + Backtrader (event-driven)
- Fees 10 bps, slippage 5 bps, stop-loss/take-profit, position sizing
- Strategies: MA crossover, RSI, MACD, momentum, mean-reversion
- Walk-forward optimization (`backtest/walk_forward.py`)

## Portfolio optimization
- PyPortfolioOpt: max_sharpe, min_volatility, efficient_risk, risk_parity
- CovarianceShrinkage.ledoit_wolf

## Risk analytics
- Historical/parametric VaR, CVaR, Monte Carlo, drawdown, stress testing

## Results
- AAPL MA crossover: total_return 2.093, Sharpe 0.884, 25 trades
- Max-Sharpe portfolio: AAPL 0.60 / MSFT 0.02 / NVDA 0.38, expected Sharpe 1.00
- Walk-forward: mean train Sharpe 1.36 → mean test Sharpe 0.76 (overfitting detected)
- `docs/backtest/walk_forward_results.md` — the honest report

## Advanced (Phase 15)
- HMM regime detection (`advanced/regime.py`) — 4 states
- Pairs trading (`advanced/pairs.py`) — cointegration + spread z-score
- Monte Carlo stress (`advanced/stress.py`)
