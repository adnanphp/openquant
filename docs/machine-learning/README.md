# Machine Learning

## Features (Phase 6)
- `ml/features.py` — returns, volatility, SMA, RSI, MACD, volume z-score, sentiment aggregates
- Every feature has `available_at` — the leakage-prevention contract
- Target: `target_up = close_{t+1} > close_t`

## Leakage audit
- `ml/leakage_audit.py` — availability, forward_fill, chronological_split, baselines
- `docs/ml/leakage_audit.md` — the audit report + decision criteria

## Models
- XGBoost, LightGBM, Random Forest, Logistic Regression (baselines)
- Walk-forward validation with purging (`ml/walk_forward.py`, embargo=1)
- MLflow tracking + model registry
- SHAP explainability (`ml/explain.py`)

## Honest results
- Walk-forward AUC ~0.50; neither model beats the majority baseline (0.5205)
- The promotion gate blocks the model: `promoted=False` (AUC 0.5043 < 0.54)
