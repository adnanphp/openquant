"""Monte Carlo stress testing: scenario generation + portfolio impact."""

from __future__ import annotations

import numpy as np
import pandas as pd

from openquant.shared.logging import get_logger

log = get_logger(__name__)


def generate_stress_scenarios(
    returns: pd.Series,
    n_scenarios: int = 1000,
    horizon: int = 20,
    shock_magnitude: float = 0.05,
) -> np.ndarray:
    """Generate stress scenarios: empirical bootstrap + shock overlay."""
    base = returns.dropna().to_numpy()
    sampled = np.random.choice(base, size=(n_scenarios, horizon), replace=True)
    # Apply a shock to the first 5 days of half the scenarios
    half = n_scenarios // 2
    sampled[:half, :5] -= shock_magnitude
    return sampled


def portfolio_stress_impact(
    returns: pd.Series,
    weights: dict[str, float],
    n_scenarios: int = 1000,
    horizon: int = 20,
) -> dict:
    """Compute the distribution of portfolio returns under stress scenarios."""
    scenarios = generate_stress_scenarios(returns, n_scenarios, horizon)
    port_ret = scenarios.mean(axis=1)
    final = (1 + port_ret).prod(axis=1) - 1
    return {
        "mean": float(final.mean()),
        "median": float(np.median(final)),
        "p5": float(np.percentile(final, 5)),
        "p95": float(np.percentile(final, 95)),
        "prob_loss_gt_10pct": float((final < -0.10).mean()),
        "n_scenarios": n_scenarios,
    }
