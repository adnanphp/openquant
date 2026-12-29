"""Drift-aware online adaptation: the four-level response ladder.

From the non-stationarity taxonomy:
  1. incremental update (gradual drift, cheap)
  2. ensemble reweight (uncertain regimes)
  3. full retrain (abrupt break — Phase 8's check_drift -> retrain)
  4. model reset (complete regime change)
"""

from __future__ import annotations

from openquant.shared.logging import get_logger

log = get_logger(__name__)


def choose_adaptation(drift_share: float, regime_changed: bool) -> str:
    """Pick the adaptation level from drift share + regime change flag.

    drift_share: 0-1, share of drifted columns (Phase 8 Evidently output)
    regime_changed: True if the HMM regime label changed recently
    """
    if regime_changed:
        return "model_reset"
    if drift_share >= 0.5:
        return "full_retrain"
    if drift_share >= 0.25:
        return "ensemble_reweight"
    if drift_share > 0.05:
        return "incremental_update"
    return "no_action"


def ensemble_reweight(
    old_weights: dict[str, float], recent_errors: dict[str, float]
) -> dict[str, float]:
    """Reweight models inversely proportional to recent error (simplified)."""
    eps = 1e-6
    inv = {m: 1.0 / (e + eps) for m, e in recent_errors.items()}
    total = sum(inv.values())
    return {m: w / total for m, w in inv.items()}
