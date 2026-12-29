"""Data contracts for the Gold marts: schema + freshness + owner."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import polars as pl

from openquant.shared.logging import get_logger

log = get_logger(__name__)

CONTRACTS: dict[str, dict] = {
    "fact_stock_prices": {
        "version": "1.0.0",
        "owner": "data-engineering",
        "freshness_hours": 24,
        "primary_key": ["symbol", "trade_date"],
        "required_columns": ["symbol", "trade_date", "close", "volume"],
        "types": {"symbol": pl.String, "trade_date": pl.Date, "close": pl.Float64},
    },
    "ml_features": {
        "version": "1.0.0",
        "owner": "ml-platform",
        "freshness_hours": 24,
        "primary_key": ["symbol", "trade_date"],
        "required_columns": ["symbol", "trade_date", "available_at", "target_up"],
        "types": {"symbol": pl.String, "trade_date": pl.Date, "target_up": pl.Int8},
    },
}


def validate_contract(df: pl.DataFrame, table_name: str) -> dict:
    """Validate a DataFrame against its contract. Returns pass/fail + errors."""
    contract = CONTRACTS.get(table_name)
    if contract is None:
        return {"table": table_name, "status": "no_contract"}

    errors = []
    for col in contract["required_columns"]:
        if col not in df.columns:
            errors.append(f"missing required column: {col}")
    for col, dtype in contract["types"].items():
        if col in df.columns and df[col].dtype != dtype:
            errors.append(f"type mismatch {col}: expected {dtype}, got {df[col].dtype}")

    # Freshness: latest available_at within the SLA
    if "available_at" in df.columns and len(df) > 0:
        latest = df["available_at"].max()
        if isinstance(latest, datetime):
            age = (
                datetime.now(UTC) - latest.replace(tzinfo=UTC)
                if latest.tzinfo is None
                else datetime.now(UTC) - latest
            )
            if age > timedelta(hours=contract["freshness_hours"]):
                errors.append(f"stale: latest available_at is {age} old")

    status = "pass" if not errors else "fail"
    log.info("contract_validated", table=table_name, status=status, errors=len(errors))
    return {"table": table_name, "version": contract["version"], "status": status, "errors": errors}
