"""Risk analytics: VaR, CVaR, Monte Carlo, drawdown, stress testing."""

from __future__ import annotations

import numpy as np
import pandas as pd

from openquant.shared.logging import get_logger

log = get_logger(__name__)


def historical_var_cvar(returns: pd.Series, confidence: float = 0.95) -> dict:
    """Historical VaR and CVaR (expected shortfall)."""
    var = float(np.percentile(returns, (1 - confidence) * 100))
    cvar = float(returns[returns <= var].mean())
    return {
        "var": var,
        "cvar": cvar,
        "confidence": confidence,
        "var_pct": var * 100,
        "cvar_pct": cvar * 100,
    }


def parametric_var_cvar(returns: pd.Series, confidence: float = 0.95) -> dict:
    """Parametric (Gaussian) VaR and CVaR."""
    from scipy.stats import norm

    mu = returns.mean()
    sigma = returns.std()
    z = norm.ppf(1 - confidence)
    var = float(mu + z * sigma)
    cvar = float(mu - sigma * norm.pdf(z) / (1 - confidence))
    return {"var": var, "cvar": cvar, "confidence": confidence}


def monte_carlo_simulation(
    returns: pd.Series,
    weights: np.ndarray,
    n_simulations: int = 10_000,
    horizon_days: int = 252,
    initial_value: float = 100_000,
) -> dict:
    """Monte Carlo portfolio simulation using Geometric Brownian Motion.

    Returns distribution percentiles and probability of loss.
    """
    mu = returns.mean()
    sigma = returns.std()

    # Simulate daily returns for the horizon
    sim_returns = np.random.normal(mu, sigma, (n_simulations, horizon_days))
    portfolio_returns = sim_returns.mean(axis=1)  # equal-weight proxy

    final_values = initial_value * (1 + portfolio_returns).prod(axis=1)
    percentiles = np.percentile(final_values, [5, 25, 50, 75, 95])

    return {
        "initial_value": initial_value,
        "mean_final": float(final_values.mean()),
        "median_final": float(np.median(final_values)),
        "percentile_5": float(percentiles[0]),
        "percentile_25": float(percentiles[1]),
        "percentile_50": float(percentiles[2]),
        "percentile_75": float(percentiles[3]),
        "percentile_95": float(percentiles[4]),
        "prob_loss": float((final_values < initial_value).mean()),
        "n_simulations": n_simulations,
    }


def drawdown_analysis(equity_curve: pd.Series) -> dict:
    """Drawdown analysis: max drawdown, duration, recovery."""
    rolling_max = equity_curve.cummax()
    drawdown = (equity_curve - rolling_max) / rolling_max
    max_dd = float(drawdown.min())

    # Duration of the max drawdown
    dd_start = drawdown.idxmin()
    recovery = equity_curve[dd_start:] >= rolling_max[dd_start]
    recovery_date = recovery.idxmax() if recovery.any() else None

    return {
        "max_drawdown": max_dd,
        "max_drawdown_pct": max_dd * 100,
        "trough_date": str(dd_start),
        "recovery_date": str(recovery_date) if recovery_date else None,
    }


def stress_test(
    returns: pd.Series,
    scenarios: dict[str, float],
) -> dict:
    """Deterministic stress scenarios: apply a shock to the return series."""
    results = {}
    for name, shock in scenarios.items():
        stressed = returns + shock
        results[name] = {
            "shock": shock,
            "stressed_return": float(stressed.mean()),
            "stressed_var_95": float(np.percentile(stressed, 5)),
        }
    return results
