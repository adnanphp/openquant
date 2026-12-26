"""SHAP explainability for the XGBoost model.

Global feature importance via mean |SHAP|; per-prediction explanations.
"""
from __future__ import annotations

import json

import numpy as np
import shap

from openquant.ml.baselines import FEATURE_COLS
from openquant.ml.features import build_feature_matrix
from openquant.shared.logging import get_logger

log = get_logger(__name__)


def compute_shap(model, X: np.ndarray, feature_names: list[str]) -> dict:
    """Compute SHAP values with TreeExplainer (efficient for tree models)."""
    explainer = shap.TreeExplainer(model)
    shap_values = explainer.shap_values(X)

    # For binary classification, shap_values may be a list [class0, class1]
    if isinstance(shap_values, list):
        sv = shap_values[1]
    else:
        sv = shap_values

    mean_abs = np.abs(sv).mean(axis=0)
    order = np.argsort(mean_abs)[::-1]

    importance = [
        {"feature": feature_names[i], "mean_abs_shap": float(mean_abs[i])}
        for i in order
    ]

    log.info("shap_computed", n_features=len(feature_names), top=importance[0])
    return {
        "importance": importance,
        "shap_values_shape": list(sv.shape),
    }


def main() -> int:
    import xgboost as xgb

    df = build_feature_matrix()
    X = df.select(FEATURE_COLS).fill_null(0).to_numpy().astype(np.float32)
    y = df["target_up"].to_numpy().astype(np.int32)

    model = xgb.XGBClassifier(
        n_estimators=300, max_depth=4, learning_rate=0.05,
        subsample=0.8, colsample_bytree=0.8, random_state=42, n_jobs=-1,
    )
    model.fit(X, y)

    result = compute_shap(model, X, FEATURE_COLS)
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    import sys

    sys.exit(main())
