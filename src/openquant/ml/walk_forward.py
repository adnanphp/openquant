"""Walk-forward validation with purging for financial time series.

Key principle: a shuffled KFold inflates accuracy by ~3.2 percentage points
on financial data (Lecture 3 §3). Walk-forward + purging is mandatory.
"""
from __future__ import annotations

import numpy as np
import polars as pl
from sklearn.model_selection import TimeSeriesSplit

from openquant.shared.logging import get_logger

log = get_logger(__name__)


def purged_walk_forward_splits(
    n_rows: int, n_splits: int = 5, embargo: int = 1
) -> list[tuple[np.ndarray, np.ndarray]]:
    """TimeSeriesSplit with an embargo (purged_size) between train and test.

    embargo=1 drops the last training observation before each test window.
    Rule of thumb for daily-priced assets with end-of-day settlement:
    use purged_size >= 1 (decisions made on the current period start
    affecting performance from the next period) [citation:4][citation:10].
    """
    tscv = TimeSeriesSplit(n_splits=n_splits)
    splits = []
    for train_idx, test_idx in tscv.split(np.arange(n_rows)):
        if embargo > 0 and len(train_idx) > embargo:
            train_idx = train_idx[:-embargo]
        splits.append((train_idx, test_idx))
    return splits


def run_walk_forward(
    model_fn,
    X: np.ndarray,
    y: np.ndarray,
    n_splits: int = 5,
    embargo: int = 1,
) -> dict:
    """Fit model_fn on each fold, return per-fold and aggregate metrics."""
    from sklearn.metrics import accuracy_score, roc_auc_score

    splits = purged_walk_forward_splits(len(X), n_splits=n_splits, embargo=embargo)
    fold_results = []

    for fold, (train_idx, test_idx) in enumerate(splits):
        X_train, X_test = X[train_idx], X[test_idx]
        y_train, y_test = y[train_idx], y[test_idx]

        if len(np.unique(y_test)) < 2:
            log.warning("fold_single_class", fold=fold, n_test=len(y_test))
            continue

        model = model_fn()
        model.fit(X_train, y_train)
        proba = model.predict_proba(X_test)[:, 1]
        pred = (proba >= 0.5).astype(int)

        fold_results.append(
            {
                "fold": fold,
                "train_size": int(len(train_idx)),
                "test_size": int(len(test_idx)),
                "accuracy": float(accuracy_score(y_test, pred)),
                "auc": float(roc_auc_score(y_test, proba)),
            }
        )

    accs = [r["accuracy"] for r in fold_results]
    aucs = [r["auc"] for r in fold_results]

    return {
        "folds": fold_results,
        "mean_accuracy": float(np.mean(accs)) if accs else None,
        "std_accuracy": float(np.std(accs)) if accs else None,
        "mean_auc": float(np.mean(aucs)) if aucs else None,
        "std_auc": float(np.std(aucs)) if aucs else None,
    }
