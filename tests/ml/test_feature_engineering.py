"""ML tests: feature engineering invariants."""

from __future__ import annotations

import pytest


@pytest.mark.ml
def test_feature_matrix_has_expected_columns():
    from openquant.ml.features import build_feature_matrix

    df = build_feature_matrix()
    required = ["symbol", "trade_date", "available_at", "ret_1d", "target_up"]
    for col in required:
        assert col in df.columns, f"missing column {col}"


@pytest.mark.ml
def test_target_is_not_null():
    """After dropping the last row per symbol, target_up must be non-null."""
    from openquant.ml.features import build_feature_matrix

    df = build_feature_matrix()
    assert df["target_up"].is_null().sum() == 0


@pytest.mark.ml
def test_returns_are_bounded():
    """1-day returns should be within a sane range (no data errors)."""
    from openquant.ml.features import build_feature_matrix

    df = build_feature_matrix()
    r = df["ret_1d"].drop_nulls()
    assert r.min() > -0.99
    assert r.max() < 1.0
