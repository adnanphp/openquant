"""CLI: ingest market, news, fundamentals, economic data.

Usage:
    python scripts/ingest.py --source market --symbols AAPL MSFT
    python scripts/ingest.py --source news --symbols AAPL --provider finnhub
    python scripts/ingest.py --source fundamentals --symbols AAPL
    python scripts/ingest.py --source economic
    python scripts/ingest.py --source all --config config/symbols.yaml
"""
from __future__ import annotations

import argparse
import sys
from datetime import date
from pathlib import Path

import yaml

from openquant.ingestion.economic import FredEconomicConnector
from openquant.ingestion.fundamentals import YFinanceFundamentalsConnector
from openquant.ingestion.market import YFinanceMarketConnector
from openquant.ingestion.news import FinnhubNewsConnector, RssNewsConnector
from openquant.shared.logging import configure_logging, get_logger
from openquant.storage.postgres import (
    ensure_tables,
    get_engine,
    record_run_finish,
    record_run_start,
    upsert_corporate_actions,
    upsert_economic,
    upsert_fundamentals,
    upsert_news,
    upsert_prices,
)

log = get_logger(__name__)


def load_symbols(config_path: str | None, cli_symbols: list[str] | None) -> tuple[list[str], date]:
    if cli_symbols:
        return [s.upper() for s in cli_symbols], date(2018, 1, 1)
    path = Path(config_path or "config/symbols.yaml")
    cfg = yaml.safe_load(path.read_text())
    return cfg["symbols"], date.fromisoformat(cfg.get("default_start", "2018-01-01"))


def run_market(engine, symbols, start, end) -> int:
    run_id = record_run_start(engine, "yfinance_market")
    rows = 0
    err = None
    try:
        c = YFinanceMarketConnector(auto_adjust=False, threads=True)
        prices = c.fetch(symbols=symbols, start=start, end=end)
        rows += upsert_prices(engine, prices)
        actions = c.fetch_corporate_actions(symbols, start=start, end=end)
        rows += upsert_corporate_actions(engine, actions)
    except Exception as exc:  # noqa: BLE001
        err = str(exc)
        log.error("market_failed", error=err)
    finally:
        record_run_finish(engine, run_id, rows=rows, error=err)
    return rows


def run_news(engine, symbols, start, end, provider: str) -> int:
    run_id = record_run_start(engine, f"{provider}_news")
    rows = 0
    err = None
    try:
        c = FinnhubNewsConnector() if provider == "finnhub" else RssNewsConnector()
        articles = c.fetch(symbols=symbols, start=start, end=end)
        rows = upsert_news(engine, articles)
    except Exception as exc:  # noqa: BLE001
        err = str(exc)
        log.error("news_failed", error=err)
    finally:
        record_run_finish(engine, run_id, rows=rows, error=err)
    return rows


def run_fundamentals(engine, symbols) -> int:
    run_id = record_run_start(engine, "yfinance_fundamentals")
    rows = 0
    err = None
    try:
        c = YFinanceFundamentalsConnector()
        snaps = c.fetch(symbols=symbols)
        rows = upsert_fundamentals(engine, snaps)
    except Exception as exc:  # noqa: BLE001
        err = str(exc)
        log.error("fundamentals_failed", error=err)
    finally:
        record_run_finish(engine, run_id, rows=rows, error=err)
    return rows


def run_economic(engine, start, end) -> int:
    run_id = record_run_start(engine, "fred_economic")
    rows = 0
    err = None
    try:
        c = FredEconomicConnector()
        obs = c.fetch(start=start, end=end)
        rows = upsert_economic(engine, obs)
    except Exception as exc:  # noqa: BLE001
        err = str(exc)
        log.error("economic_failed", error=err)
    finally:
        record_run_finish(engine, run_id, rows=rows, error=err)
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description="OpenQuant ingestion")
    parser.add_argument("--source", default="market",
                        choices=["market", "news", "fundamentals", "economic", "all"])
    parser.add_argument("--provider", default="finnhub", choices=["finnhub", "rss"])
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

    sources = (
        ["market", "news", "fundamentals", "economic"]
        if args.source == "all" else [args.source]
    )
    for src in sources:
        if src == "market":
            n = run_market(engine, symbols, start, end)
        elif src == "news":
            n = run_news(engine, symbols, start, end, args.provider)
        elif src == "fundamentals":
            n = run_fundamentals(engine, symbols)
        else:
            n = run_economic(engine, start, end)
        log.info("source_done", source=src, rows=n)

    return 0


if __name__ == "__main__":
    sys.exit(main())
