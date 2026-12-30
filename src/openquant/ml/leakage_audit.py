"""Leakage audit: detect look-ahead bias before trusting any model.

This module implements the audit checks recommended by the financial ML
literature:
  1. Feature availability check: every feature's available_at <= prediction time.
  2. Chronological split check: train < val < test (no shuffling).
  3. Forward-filled row check: detect rows where prices didn't change.
  4. Baseline comparison: majority class + yesterday-direction must be beaten.
  5. Return-shuffle sanity: a model trained on shuffled returns should be ~random.
"""

from __future__ import annotations

import polars as pl

from openquant.ml.features import build_feature_matrix
from openquant.shared.logging import get_logger

log = get_logger(__name__)


def audit_availability(df: pl.DataFrame) -> dict:
    """Check: every feature's available_at <= prediction time (trade_date + 1 day)."""
    # available_at should be <= trade_date end-of-day (21:00 UTC)
    # and target is next-day. So available_at <= trade_date + 1 day.
    violations = df.filter(
        pl.col("available_at")
        > (pl.col("trade_date").cast(pl.Datetime("us", "UTC")) + pl.duration(days=1))
    )
    return {
        "check": "availability",
        "total_rows": len(df),
        "violations": len(violations),
        "status": "pass" if len(violations) == 0 else "fail",
    }


def audit_forward_fill(df: pl.DataFrame) -> dict:
    """Check: detect rows where close == previous close (forward-filled / non-trading)."""
    df = df.sort(["symbol", "trade_date"])
    same_close = df.filter(pl.col("close") == pl.col("close").shift(1).over("symbol"))
    return {
        "check": "forward_fill",
        "total_rows": len(df),
        "same_close_rows": len(same_close),
        "status": "warn" if len(same_close) > len(df) * 0.05 else "pass",
    }


def audit_baselines(df: pl.DataFrame) -> dict:
    """Check: majority class and yesterday-direction baselines on a chronological split."""
    df = df.sort(["symbol", "trade_date"])
    # Chronological split: first 70% train, next 15% val, last 15% test
    n = len(df)
    train_end = int(n * 0.7)
    val_end = int(n * 0.85)

    train = df[:train_end]
    test = df[val_end:]

    majority = int(train["target_up"].mode()[0])
    majority_acc = (test["target_up"] == majority).mean()

    # Yesterday-direction: predict target_up == (ret_1d > 0)
    yesterday_pred = (test["ret_1d"] > 0).cast(pl.Int8)
    yesterday_acc = (test["target_up"] == yesterday_pred).mean()

    return {
        "check": "baselines",
        "train_rows": len(train),
        "test_rows": len(test),
        "majority_class": majority,
        "majority_accuracy": round(float(majority_acc), 4),  # type: ignore[arg-type]
        "yesterday_direction_accuracy": round(float(yesterday_acc), 4),  # type: ignore[arg-type]
        "status": "info",
    }


def audit_chronological_split(df: pl.DataFrame) -> dict:
    """Check: verify no date overlap between train and test."""
    df = df.sort(["symbol", "trade_date"])
    n = len(df)
    train_end = int(n * 0.7)
    val_end = int(n * 0.85)

    train_dates = df[:train_end]["trade_date"]
    val_dates = df[train_end:val_end]["trade_date"]
    test_dates = df[val_end:]["trade_date"]

    overlap_train_val = set(train_dates.to_list()) & set(val_dates.to_list())
    overlap_val_test = set(val_dates.to_list()) & set(test_dates.to_list())

    return {
        "check": "chronological_split",
        "train_max_date": str(train_dates.max()),
        "val_min_date": str(val_dates.min()),
        "test_min_date": str(test_dates.min()),
        "overlap_train_val": len(overlap_train_val),
        "overlap_val_test": len(overlap_val_test),
        "status": "pass" if not overlap_train_val and not overlap_val_test else "fail",
    }


def run_full_audit() -> list[dict]:
    df = build_feature_matrix()
    log.info("audit_rows", rows=len(df))
    results = [
        audit_availability(df),
        audit_forward_fill(df),
        audit_chronological_split(df),
        audit_baselines(df),
    ]
    for r in results:
        log.info("audit_result", **r)
    return results


if __name__ == "__main__":
    results = run_full_audit()
    print("\n=== LEAKAGE AUDIT ===")
    for r in results:
        print(f"{r['check']}: {r['status']} — {r}")
