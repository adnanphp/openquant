"""MLflow model registry with promotion gates.

A model version is promoted from Staging to Production only if:
  1. Leakage audit passed (availability, chronological split)
  2. Walk-forward AUC >= 0.54 (the honest-ML threshold)
  3. Beats the majority-class baseline out-of-sample
"""
from __future__ import annotations

import mlflow
from mlflow.tracking import MlflowClient

from openquant.shared.logging import get_logger

log = get_logger(__name__)

MODEL_NAME = "openquant_direction_xgb"
PROMOTION_AUC_THRESHOLD = 0.54
MAJORITY_BASELINE_ACCURACY = 0.5205


def promote_if_gate_passes(
    run_id: str,
    *,
    walk_forward_auc: float,
    test_accuracy: float,
    leakage_audit_passed: bool,
    model_name: str = MODEL_NAME,
) -> dict:
    """Promote a model version to Production only if all gates pass.

    Returns the decision with reasons.
    """
    client = MlflowClient()

    # Ensure the registered model exists (create_model_version requires it)
    try:
        client.create_registered_model(model_name)
    except Exception:
        pass  # already exists

    # Create the model version in Staging
    mv = client.create_model_version(
        name=model_name,
        source=f"runs:/{run_id}/model",
        run_id=run_id,
    )
    client.transition_model_version_stage(
        name=model_name,
        version=mv.version,
        stage="Staging",
        archive_existing_versions=False,
    )

    failures = []
    if not leakage_audit_passed:
        failures.append("leakage_audit_failed")
    if walk_forward_auc < PROMOTION_AUC_THRESHOLD:
        failures.append(
            f"walk_forward_auc={walk_forward_auc:.4f} < {PROMOTION_AUC_THRESHOLD}"
        )
    if test_accuracy <= MAJORITY_BASELINE_ACCURACY:
        failures.append(
            f"test_accuracy={test_accuracy:.4f} <= majority={MAJORITY_BASELINE_ACCURACY}"
        )

    if failures:
        client.set_model_version_tag(
            name=model_name, version=mv.version, key="rejected_reason", value="; ".join(failures)
        )
        log.warning("promotion_blocked", version=mv.version, reasons=failures)
        return {"promoted": False, "version": mv.version, "reasons": failures}

    client.transition_model_version_stage(
        name=model_name,
        version=mv.version,
        stage="Production",
        archive_existing_versions=True,
    )
    client.set_model_version_tag(
        name=model_name, version=mv.version, key="promoted_reason", value="all_gates_passed"
    )
    log.info("promoted_to_production", version=mv.version)
    return {"promoted": True, "version": mv.version, "reasons": []}


def get_production_model(model_name: str = MODEL_NAME) -> str | None:
    """Return the Production version number, or None."""
    client = MlflowClient()
    versions = client.get_latest_versions(model_name, stages=["Production"])
    return versions[0].version if versions else None
