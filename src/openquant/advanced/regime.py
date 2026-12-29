"""Regime detection with a Gaussian Hidden Markov Model.

Four states on daily returns: Bull / Bear / Sideways / High-Volatility.
Parameters via Baum-Welch EM (hmmlearn).
"""
from __future__ import annotations

import numpy as np
import polars as pl
from hmmlearn.hmm import GaussianHMM

from openquant.shared.logging import get_logger

log = get_logger(__name__)

REGIME_LABELS = ["bull", "bear", "sideways", "high_volatility"]


def fit_regime_hmm(returns: np.ndarray, n_states: int = 4, seed: int = 42) -> GaussianHMM:
    """Fit a Gaussian HMM on a 1-D return series."""
    model = GaussianHMM(
        n_components=n_states,
        covariance_type="full",
        n_iter=200,
        random_state=seed,
        tol=1e-4,
    )
    model.fit(returns.reshape(-1, 1))
    return model


def label_regimes(model: GaussianHMM, returns: np.ndarray) -> np.ndarray:
    """Assign each observation to its most likely state."""
    return model.predict(returns.reshape(-1, 1))


def map_states_to_labels(model: GaussianHMM) -> dict[int, str]:
    """Map HMM state indices to semantic labels by mean return + volatility."""
    means = model.means_.flatten()
    vols = np.sqrt(np.array([np.diag(c)[0] for c in model.covars_]))

    order = np.argsort(means)  # lowest mean -> highest
    mapping: dict[int, str] = {}
    # highest mean + low vol = bull; lowest mean = bear; highest vol = high_vol
    vol_order = np.argsort(vols)
    high_vol_state = int(vol_order[-1])
    bull_state = int(order[-1])
    bear_state = int(order[0])

    for s in range(model.n_components):
        if s == high_vol_state and s not in (bull_state, bear_state):
            mapping[s] = "high_volatility"
        elif s == bull_state:
            mapping[s] = "bull"
        elif s == bear_state:
            mapping[s] = "bear"
        else:
            mapping[s] = "sideways"
    return mapping


def detect_regimes(df: pl.DataFrame, symbol: str) -> pl.DataFrame:
    """Fit HMM on a symbol's returns and return a DataFrame with regime labels.

    df: columns [trade_date, ret_1d] sorted by trade_date
    """
    returns = df["ret_1d"].drop_nulls().to_numpy()
    if len(returns) < 100:
        log.warning("too_few_returns", symbol=symbol, n=len(returns))
        return pl.DataFrame()

    model = fit_regime_hmm(returns)
    states = label_regimes(model, returns)
    mapping = map_states_to_labels(model)
    labels = [mapping[int(s)] for s in states]

    out = df.drop_nulls(subset=["ret_1d"]).with_columns(
        pl.Series("regime", labels)
    )
    log.info("regimes_detected", symbol=symbol, states=mapping)
    return out
