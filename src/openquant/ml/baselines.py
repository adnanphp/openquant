"""Baseline models: majority class, yesterday-direction, logistic regression.

A model that doesn't beat these out-of-sample is not a signal.
"""

from __future__ import annotations

from typing import Any

import polars as pl

from openquant.ml.features import build_feature_matrix
from openquant.shared.logging import get_logger

log = get_logger(__name__)

FEATURE_COLS = [
    "ret_1d",
    "ret_5d",
    "ret_20d",
    "vol_20d",
    "sma_20",
    "sma_50",
    "rsi_14",
    "macd",
    "volume_zscore",
    "sentiment_mean",
    "sentiment_std",
    "sentiment_count",
    "sentiment_positive_ratio",
    "sentiment_negative_ratio",
]


def chronological_split(df: pl.DataFrame, train_frac: float = 0.7, val_frac: float = 0.15):
    """Split by TIME, not by row index.

    Sort by trade_date only (all symbols on the same date stay together),
    then cut at date boundaries. Zero date overlap between splits.
    """
    df = df.sort("trade_date")
    unique_dates = df["trade_date"].unique().sort().to_list()
    n_dates = len(unique_dates)
    train_end_date = unique_dates[int(n_dates * train_frac) - 1]
    val_end_date = unique_dates[int(n_dates * (train_frac + val_frac)) - 1]

    train = df.filter(pl.col("trade_date") <= train_end_date)
    val = df.filter(
        (pl.col("trade_date") > train_end_date) & (pl.col("trade_date") <= val_end_date)
    )
    test = df.filter(pl.col("trade_date") > val_end_date)
    return train, val, test


def evaluate_baselines() -> dict:
    df = build_feature_matrix()
    train, val, test = chronological_split(df)

    results: dict[str, dict[str, Any]] = {}

    # Majority class
    majority = int(train["target_up"].mode()[0])
    results["majority_class"] = {
        "prediction": majority,
        "test_accuracy": round(float((test["target_up"] == majority).mean()), 4),
    }

    # Yesterday-direction
    y_pred = (test["ret_1d"] > 0).cast(pl.Int8)
    results["yesterday_direction"] = {
        "test_accuracy": round(float((test["target_up"] == y_pred).mean()), 4),
    }

    # Logistic regression (sklearn)
    try:
        from sklearn.linear_model import LogisticRegression
        from sklearn.preprocessing import StandardScaler

        train_x = train.select(FEATURE_COLS).fill_null(0).to_numpy()
        train_y = train["target_up"].to_numpy()
        test_x = test.select(FEATURE_COLS).fill_null(0).to_numpy()
        test_y = test["target_up"].to_numpy()

        scaler = StandardScaler().fit(train_x)
        clf = LogisticRegression(max_iter=1000).fit(scaler.transform(train_x), train_y)
        pred = clf.predict(scaler.transform(test_x))
        results["logistic_regression"] = {
            "test_accuracy": round(float((pred == test_y).mean()), 4),
            "n_features": len(FEATURE_COLS),
        }
    except Exception as exc:
        results["logistic_regression"] = {"error": str(exc)}

    return results


if __name__ == "__main__":
    import json

    results = evaluate_baselines()
    print(json.dumps(results, indent=2))
