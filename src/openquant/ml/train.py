"""Train XGBoost + LightGBM with MLflow tracking and walk-forward validation."""
from __future__ import annotations

import json
from datetime import datetime, UTC

import mlflow
import mlflow.lightgbm
import mlflow.xgboost
import numpy as np
import polars as pl
from sklearn.metrics import accuracy_score, roc_auc_score

from openquant.ml.baselines import FEATURE_COLS, chronological_split
from openquant.ml.features import build_feature_matrix
from openquant.ml.walk_forward import run_walk_forward
from openquant.shared.logging import get_logger

log = get_logger(__name__)

MLFLOW_EXPERIMENT = "openquant_phase6"


def _prepare_data() -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    df = build_feature_matrix()
    train, val, test = chronological_split(df)

    def _xy(d):
        X = d.select(FEATURE_COLS).fill_null(0).to_numpy().astype(np.float32)
        y = d["target_up"].to_numpy().astype(np.int32)
        return X, y

    X_tr, y_tr = _xy(train)
    X_te, y_te = _xy(test)
    return X_tr, y_tr, X_te, y_te


def _log_and_register(run_name: str, model, X_test, y_test, params: dict, framework: str):
    """Log params/metrics/model to MLflow and register in the model registry."""
    with mlflow.start_run(run_name=run_name) as run:
        mlflow.log_params(params)
        mlflow.set_tag("framework", framework)
        mlflow.set_tag("phase", "phase6")

        proba = model.predict_proba(X_test)[:, 1]
        pred = (proba >= 0.5).astype(int)
        metrics = {
            "test_accuracy": float(accuracy_score(y_test, pred)),
            "test_auc": float(roc_auc_score(y_test, proba)),
        }
        mlflow.log_metrics(metrics)

        if framework == "xgboost":
            mlflow.xgboost.log_model(model, name="model")
        elif framework == "lightgbm":
            mlflow.lightgbm.log_model(model, name="model")

        log.info("mlflow_run_logged", run_id=run.info.run_id, **metrics)
        return run.info.run_id, metrics


def train_xgboost(X_train, y_train, X_test, y_test) -> dict:
    import xgboost as xgb

    params = {
        "n_estimators": 300,
        "max_depth": 4,
        "learning_rate": 0.05,
        "subsample": 0.8,
        "colsample_bytree": 0.8,
        "eval_metric": "logloss",
        "random_state": 42,
        "n_jobs": -1,
    }
    model = xgb.XGBClassifier(**params)
    model.fit(X_train, y_train)

    run_id, metrics = _log_and_register(
        "xgb_baseline", model, X_test, y_test, params, "xgboost"
    )

    # Walk-forward validation
    def model_fn():
        return xgb.XGBClassifier(**params)

    wf = run_walk_forward(model_fn, X_train, y_train, n_splits=5, embargo=1)
    log.info("xgb_walk_forward", **{k: v for k, v in wf.items() if k != "folds"})
    return {"run_id": run_id, "metrics": metrics, "walk_forward": wf}


def train_lightgbm(X_train, y_train, X_test, y_test) -> dict:
    import lightgbm as lgb

    params = {
        "n_estimators": 300,
        "max_depth": 4,
        "learning_rate": 0.05,
        "subsample": 0.8,
        "colsample_bytree": 0.8,
        "random_state": 42,
        "n_jobs": -1,
        "verbose": -1,
    }
    model = lgb.LGBMClassifier(**params)
    model.fit(X_train, y_train)

    run_id, metrics = _log_and_register(
        "lgbm_baseline", model, X_test, y_test, params, "lightgbm"
    )

    def model_fn():
        return lgb.LGBMClassifier(**params)

    wf = run_walk_forward(model_fn, X_train, y_train, n_splits=5, embargo=1)
    log.info("lgbm_walk_forward", **{k: v for k, v in wf.items() if k != "folds"})
    return {"run_id": run_id, "metrics": metrics, "walk_forward": wf}


def main() -> int:
    import os
    mlflow.set_tracking_uri(os.environ.get("MLFLOW_TRACKING_URI", "http://localhost:5000"))
    mlflow.set_experiment(MLFLOW_EXPERIMENT)

    X_train, y_train, X_test, y_test = _prepare_data()
    log.info("data_prepared", train=len(X_train), test=len(X_test))

    results = {
        "xgboost": train_xgboost(X_train, y_train, X_test, y_test),
        "lightgbm": train_lightgbm(X_train, y_train, X_test, y_test),
    }

    print(json.dumps(results, indent=2))
    return 0


if __name__ == "__main__":
    import sys

    sys.exit(main())
