"""Portfolio optimization: mean-variance, min-vol, max-Sharpe, risk-parity."""
from __future__ import annotations

import pandas as pd
from pypfopt import EfficientFrontier, expected_returns, risk_models
from pypfopt.discrete_allocation import DiscreteAllocation, get_latest_prices

from openquant.shared.logging import get_logger

log = get_logger(__name__)


def optimize_portfolio(
    prices: pd.DataFrame,
    method: str = "max_sharpe",
    total_portfolio_value: float = 100_000,
) -> dict:
    """Run portfolio optimization and return weights + expected performance.

    Methods: max_sharpe, min_volatility, efficient_risk, risk_parity.
    """
    mu = expected_returns.mean_historical_return(prices)
    S = risk_models.CovarianceShrinkage(prices).ledoit_wolf()

    ef = EfficientFrontier(mu, S)

    if method == "max_sharpe":
        weights = ef.max_sharpe()
    elif method == "min_volatility":
        weights = ef.min_volatility()
    elif method == "efficient_risk":
        weights = ef.efficient_risk(target_volatility=0.15)
    elif method == "risk_parity":
        from pypfopt import RiskParity
        weights = RiskParity(mu, S).min_volatility()
    else:
        raise ValueError(f"Unknown method: {method}")

    cleaned = ef.clean_weights()
    performance = ef.portfolio_performance(verbose=False)

    # Discrete allocation (how many shares to buy)
    latest_prices = get_latest_prices(prices)
    da = DiscreteAllocation(cleaned, latest_prices, total_portfolio_value=total_portfolio_value)
    allocation, leftover = da.lp_portfolio()

    result = {
        "method": method,
        "weights": dict(cleaned),
        "expected_return": float(performance[0]),
        "expected_volatility": float(performance[1]),
        "expected_sharpe": float(performance[2]),
        "discrete_allocation": allocation,
        "leftover_cash": float(leftover),
    }
    log.info("portfolio_optimized", method=method, sharpe=round(result["expected_sharpe"], 4))
    return result
