"""CLI: ingest market data via yfinance into Postgres.

Usage:
    python scripts/ingest.py --symbols AAPL MSFT --start 2024-01-01
    python scripts/ingest.py --config config/symbols.yaml
"""
from __future__ import annotations

import argparse
import sys
from datetime import date
from pathlib import Path

import yaml

from openquant.ingestion.market import YFinanceMarketConnector
from openquant.shared.logging import configure_logging, get_logger
from openquant.storage.postgres import (
    ensure_tables,
    get_engine,
    record_run_finish,
    record_run_start,
    upsert_corporate_actions,
    upsert_prices,
)

log = get_logger(__name__)


def load_symbols(config_path: str | None, cli_symbols: list[str] | None) -> tuple[list[str], date]:
    if cli_symbols:
        return [s.upper() for s in cli_symbols], date(2018, 1, 1)
    path = Path(config_path or "config/symbols.yaml")
    cfg = yaml.safe_load(path.read_text())
    return cfg["symbols"], date.fromisoformat(cfg.get("default_start", "2018-01-01"))


def main() -> int:
    parser = argparse.ArgumentParser(description="OpenQuant market ingestion (yfinance)")
    parser.add_argument("--config", default="config/symbols.yaml")
    parser.add_argument("--symbols", nargs="*")
    parser.add_argument("--start")
    parser.add_argument("--end")
    parser.add_argument("--log-level", default="INFO")
    args = parser.parse_args()

    configure_logging(args.log_level)
    symbols, default_start = load_symbols(args.config, args.symbols)
    start = date.fromisoformat(args.start) if args.start else default_start
    end = date.fromisoformat(args.end) if args.end else None

    engine = get_engine()
    ensure_tables(engine)

    run_id = record_run_start(engine, "yfinance_market")
    rows_total = 0
    error: str | None = None
    try:
        connector = YFinanceMarketConnector(auto_adjust=False, threads=True)
        log.info("fetching_prices", symbols=symbols, start=start.isoformat())
        prices = connector.fetch(symbols=symbols, start=start, end=end)
        rows_total += upsert_prices(engine, prices)
        log.info("prices_upserted", rows=len(prices))

        log.info("fetching_corporate_actions", symbols=symbols)
        actions = connector.fetch_corporate_actions(symbols, start=start, end=end)
        rows_total += upsert_corporate_actions(engine, actions)
        log.info("corporate_actions_upserted", rows=len(actions))

    except Exception as exc:  # noqa: BLE001
        error = str(exc)
        log.error("ingestion_failed", error=error)
    finally:
        record_run_finish(engine, run_id, rows=rows_total, error=error)

    return 1 if error else 0


if __name__ == "__main__":
    sys.exit(main())
