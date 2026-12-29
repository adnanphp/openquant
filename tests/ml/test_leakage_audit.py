"""ML tests: leakage audit + promotion gate.

These are the tests that prove the Phase 6-8 discipline:
  - feature availability (no look-ahead)
  - chronological split (no date overlap)
  - baselines computed
  - promotion gate blocks the honest model
"""

from __future__ import annotations

import pytest


@pytest.mark.ml
def test_availability_check_passes():
    """Every feature's available_at must be <= trade_date + 1 day."""
    from openquant.ml.features import build_feature_matrix
    from openquant.ml.leakage_audit import audit_availability

    df = build_feature_matrix()
    result = audit_availability(df)
    assert result["status"] == "pass", f"availability violations: {result}"
    assert result["violations"] == 0


@pytest.mark.ml
def test_chronological_split_no_overlap():
    """Train/val/test must have zero date overlap."""
    from openquant.ml.baselines import chronological_split
    from openquant.ml.features import build_feature_matrix

    df = build_feature_matrix()
    train, val, test = chronological_split(df)
    assert train["trade_date"].max() < val["trade_date"].min()
    assert val["trade_date"].max() < test["trade_date"].min()


@pytest.mark.ml
def test_promotion_gate_blocks_low_auc():
    """The gate must reject a model with walk-forward AUC < 0.54."""
    from openquant.ml.registry import promote_if_gate_passes

    result = promote_if_gate_passes(
        run_id="test-run",
        walk_forward_auc=0.5043,
        test_accuracy=0.5059,
        leakage_audit_passed=True,
    )
    assert result["promoted"] is False
    reasons = " ".join(result["reasons"])
    assert "walk_forward_auc" in reasons
    assert "test_accuracy" in reasons


@pytest.mark.ml
def test_promotion_gate_blocks_failed_audit():
    """The gate must reject even a high-AUC model if the audit failed."""
    from openquant.ml.registry import promote_if_gate_passes

    result = promote_if_gate_passes(
        run_id="test-run",
        walk_forward_auc=0.60,
        test_accuracy=0.55,
        leakage_audit_passed=False,
    )
    assert result["promoted"] is False
    assert any("leakage_audit" in r for r in result["reasons"])
