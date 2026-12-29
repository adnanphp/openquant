"""Data drift detection with Evidently 0.7+ Snapshot API.

In 0.7+, snapshot.dict()["metrics"] is a list of entries with
metric_name + value (not metric + result). Read by metric name,
not list position — the old ["metrics"][0]["result"] path is pre-0.7.
"""

from __future__ import annotations

import pandas as pd
from evidently import Report
from evidently.presets import DataDriftPreset
from sqlalchemy import text

from openquant.shared.logging import get_logger
from openquant.storage.postgres import get_engine

log = get_logger(__name__)

DRIFT_COLUMNS = ["ret_1d", "ret_5d", "vol_20d", "rsi_14", "macd", "volume_zscore", "sentiment_mean"]


def load_features_df(limit: int | None = None) -> pd.DataFrame:
    engine = get_engine()
    sql = (
        "SELECT ret_1d, ret_5d, vol_20d, rsi_14, macd, volume_zscore, sentiment_mean "
        "FROM ml_features ORDER BY trade_date"
    )
    if limit:
        sql += f" LIMIT {int(limit)}"
    with engine.connect() as conn:
        result = conn.execute(text(sql))
        return pd.DataFrame(result.fetchall(), columns=list(result.keys()))


def detect_data_drift(
    reference: pd.DataFrame,
    current: pd.DataFrame,
    columns: list[str] | None = None,
    sample_size: int = 5000,
) -> dict:
    cols = columns or DRIFT_COLUMNS
    usable = [c for c in cols if reference[c].notna().any() and current[c].notna().any()]
    if not usable:
        return {
            "dataset_drift": False,
            "share_of_drifted_columns": 0.0,
            "number_of_columns": 0,
            "number_of_drifted_columns": 0,
            "note": "no usable columns",
        }
    ref = reference[usable].dropna()
    cur = current[usable].dropna()
    if len(ref) > sample_size:
        ref = ref.sample(sample_size, random_state=42)
    if len(cur) > sample_size:
        cur = cur.sample(sample_size, random_state=42)

    report = Report([DataDriftPreset()])
    snapshot = report.run(current_data=cur, reference_data=ref)
    data = snapshot.dict()

    # 0.7+ structure: metrics list with metric_name + value
    # Dataset-level drift is in the DriftedColumnsCount metric
    dataset_drift = False
    share_drifted = 0.0
    n_drifted = 0
    n_columns = len(usable)
    for m in data.get("metrics", []):
        name = m.get("metric_name", "")
        if name.startswith("DriftedColumnsCount") or "DriftedColumns" in name:
            val = m.get("value", {})
            share_drifted = float(val.get("share", 0.0))
            dataset_drift = share_drifted >= 0.5  # Evidently default: 50% threshold
            n_drifted = int(val.get("count", 0))
            break

    return {
        "dataset_drift": dataset_drift,
        "share_of_drifted_columns": share_drifted,
        "number_of_columns": n_columns,
        "number_of_drifted_columns": n_drifted,
        "usable_columns": usable,
    }
