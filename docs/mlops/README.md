# MLOps

## Experiment tracking (Phase 6-8)
- MLflow with sqlite backend (`sqlite:////opt/airflow/mlflow.db`)
- Walk-forward runs logged; metrics + artifacts
- Model registry: `openquant_direction_xgb`

## Promotion gates
- `ml/registry.py` — `promote_if_gate_passes`
- Gates: leakage audit passed + walk-forward AUC ≥ 0.54 + beats majority
- **Correctly blocks the honest model**: `promoted=False`

## Feature store (Phase 8)
- Feast: local provider, sqlite online store
- `feature_store/feature_repo/` — entity + feature view + materialize

## Drift detection (Phase 8)
- Evidently DataDriftPreset (version-aware 0.7+ API)
- 6 usable columns, share 0.167, `dataset_drift: False`
- Retraining DAG `openquant_ml_retraining`: check_drift → retrain → promote
- Adaptation ladder (Phase 15): incremental → ensemble → retrain → reset
