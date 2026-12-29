"""Models: MLflow registry inspection (read-only)."""

from __future__ import annotations

import os

from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/models", tags=["models"])


@router.get("")
async def list_models():
    """List registered models and their versions (via MLflow registry)."""
    from mlflow.tracking import MlflowClient

    os.environ.setdefault("MLFLOW_TRACKING_URI", "sqlite:////opt/airflow/mlflow.db")
    try:
        client = MlflowClient()
        models = client.search_registered_models()
        out = []
        for m in models:
            versions = client.search_model_versions(f"name='{m.name}'")
            out.append(
                {
                    "name": m.name,
                    "latest_versions": [
                        {"version": v.version, "stage": v.current_stage, "tags": v.tags}
                        for v in versions
                    ],
                }
            )
        return out
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"MLflow unavailable: {exc}") from exc
