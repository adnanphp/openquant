"""FRED economic-indicator connector.

Series IDs (the canonical FRED IDs for the roadmap indicators):
  DGS10          — 10-year Treasury rate
  CPIAUCSL       — CPI (inflation)
  UNRATE         — unemployment rate
  GDP            — GDP
  FEDFUNDS       — effective federal funds rate

FRED free tier: ~120 req/min [citation:11].
"""

from __future__ import annotations

from datetime import date
from typing import Any, cast

import httpx

from openquant.ingestion.base import BaseConnector, retry_with_backoff
from openquant.ingestion.models import EconomicObservation
from openquant.shared.config import get_settings
from openquant.shared.logging import get_logger

log = get_logger(__name__)

FRED_BASE = "https://api.stlouisfed.org/fred"

# Series used by OpenQuant (Phase 6 feature engineering)
DEFAULT_SERIES: dict[str, str] = {
    "DGS10": "10y_treasury",
    "CPIAUCSL": "cpi",
    "UNRATE": "unemployment",
    "GDP": "gdp",
    "FEDFUNDS": "fed_funds",
}


class FredEconomicConnector(BaseConnector):
    name = "fred_economic"

    def __init__(self, series_ids: list[str] | None = None) -> None:
        self.series_ids = series_ids or list(DEFAULT_SERIES.keys())

    def fetch(
        self,
        symbols: list[str] | None = None,  # unused — kept for BaseConnector signature
        start: date | None = None,
        end: date | None = None,
    ) -> list[dict[str, Any]]:
        key = get_settings().fred_api_key
        if not key:
            raise ValueError("FRED_API_KEY not set in .env")

        params_base: dict[str, str] = {
            "api_key": key,
            "file_type": "json",
        }
        if start:
            params_base["observation_start"] = start.isoformat()
        if end:
            params_base["observation_end"] = end.isoformat()

        observations: list[dict[str, Any]] = []
        with httpx.Client(timeout=30.0) as client:
            for sid in self.series_ids:

                def _get(series_id: str = sid) -> dict[str, Any]:
                    r = client.get(
                        f"{FRED_BASE}/series/observations",
                        params={"series_id": series_id, **params_base},
                    )
                    r.raise_for_status()
                    return cast(dict[str, Any], r.json())

                try:
                    data = retry_with_backoff(_get, label=f"fred.{sid}")
                except Exception as exc:  # noqa: BLE001
                    log.warning("fred_fetch_failed", series_id=sid, error=str(exc))
                    continue

                for obs in data.get("observations", []):
                    try:
                        rec = EconomicObservation(
                            series_id=sid,
                            observation_date=date.fromisoformat(obs["date"]),
                            value=obs.get("value"),
                        )
                    except Exception as exc:  # noqa: BLE001
                        log.warning("fred_validate_failed", series_id=sid, error=str(exc))
                        continue
                    observations.append(rec.model_dump(mode="json"))
        return observations
