"""CLI: ingest market, news, fundamentals, economic data.

Supports both full backfill and incremental mode:
    --incremental   fetch only data after what is already stored

Usage:
    python scripts/ingest.py --source market --symbols AAPL MSFT --start 2024-01-01
    python scripts/ingest.py --source market --symbols AAPL --incremental
    python scripts/ingest.py --source news --provider finnhub --symbols AAPL --incremental
    python scripts/ingest.py --source economic --incremental
    python scripts/ingest.py --source all --config config/symbols.yaml --incremental
"""
from __future__ import annotations

import argparse
import sys
from datetime import date, timedelta
from pathlib import Path

import yaml

from openquant.ingestion.economic import FredEconomicConnector
from openquant.ingestion.fundamentals import YFinanceFundamentalsConnector
from openquant.ingestion.market import YFinanceMarketConnector
from openquant.ingestion.news import FinnhubNewsConnector, RssNewsConnector
from openquant.shared.logging import configure_logging, get_logger
from openquant.storage.postgres import (
    get_engine,
    has_fundamental_today,
    max_economic_date,
    max_news_published_at,
    max_trade_date,
    record_run_finish,
    record_run_start,
    upsert_corporate_actions,
    upsert_economic,
    upsert_fundamentals,
    upsert_news,
    upsert_prices,
)
from openquant.storage.schema import ensure_schema

log = get_logger(__name__)


def load_symbols(config_path: str | None, cli_symbols: list[str] | None) -> tuple[list[str], date]:
    if cli_symbols:
        return [s.upper() for s in cli_symbols], date(2018, 1, 1)
    path = Path(config_path or "config/symbols.yaml")
    cfg = yaml.safe_load(path.read_text())
    return cfg["symbols"], date.fromisoformat(cfg.get("default_start", "2018-01-01"))


def run_market(engine, symbols, start, end, *, incremental: bool) -> int:
    """Incremental: per symbol, start after its max(trade_date)."""
    run_id = record_run_start(engine, "yfinance_market")
    rows = 0
    err = None
    try:
        c = YFinanceMarketConnector(auto_adjust=False, threads=True)
        for sym in symbols:
            if incremental:
                latest = max_trade_date(engine, sym)
                if latest is not None:
                    # start the day after the latest stored row
                    sym_start = latest + timedelta(days=1)
                else:
                    sym_start = start
            else:
                sym_start = start

            if end is not None and sym_start > end:
                log.info("market_symbol_up_to_date", symbol=sym, latest=str(sym_start))
                continue

            log.info("market_fetching", symbol=sym, start=sym_start.isoformat())
            prices = c.fetch(symbols=[sym], start=sym_start, end=end)
            rows += upsert_prices(engine, prices)

            # Corporate actions: fetch the whole window once per symbol,
            # but only when incremental can't rely on an existing max_date
            # (actions are rare; a short overlap is cheap)
            actions = c.fetch_corporate_actions([sym], start=start, end=end)
            rows += upsert_corporate_actions(engine, actions)
    except Exception as exc:  # noqa: BLE001
        err = str(exc)
        log.error("market_failed", error=err)
    finally:
        record_run_finish(engine, run_id, rows=rows, error=err)
    return rows


def run_news(engine, symbols, start, end, provider: str, *, incremental: bool) -> int:
    run_id = record_run_start(engine, f"{provider}_news")
    rows = 0
    err = None
    try:
        c = FinnhubNewsConnector() if provider == "finnhub" else RssNewsConnector()
        for sym in symbols:
            if incremental:
                latest = max_news_published_at(engine, provider if provider == "finnhub" else "google_rss", sym)
                sym_start = latest.date() if latest else start
            else:
                sym_start = start
            log.info("news_fetching", symbol=sym, provider=provider, start=sym_start.isoformat())
            articles = c.fetch(symbols=[sym], start=sym_start, end=end)
            rows += upsert_news(engine, articles)
    except Exception as exc:  # noqa: BLE001
        err = str(exc)
        log.error("news_failed", error=err)
    finally:
        record_run_finish(engine, run_id, rows=rows, error=err)
    return rows


def run_fundamentals(engine, symbols, *, incremental: bool) -> int:
    run_id = record_run_start(engine, "yfinance_fundamentals")
    rows = 0
    err = None
    try:
        c = YFinanceFundamentalsConnector()
        today = date.today()
        targets = []
        for sym in symbols:
            if incremental and has_fundamental_today(engine, sym, today):
                log.info("fundamentals_up_to_date", symbol=sym, date=str(today))
                continue
            targets.append(sym)
        if targets:
            snaps = c.fetch(symbols=targets)
            rows = upsert_fundamentals(engine, snaps)
    except Exception as exc:  # noqa: BLE001
        err = str(exc)
        log.error("fundamentals_failed", error=err)
    finally:
        record_run_finish(engine, run_id, rows=rows, error=err)
    return rows


def run_economic(engine, start, end, *, incremental: bool) -> int:
    run_id = record_run_start(engine, "fred_economic")
    rows = 0
    err = None
    try:
        c = FredEconomicConnector()
        if incremental:
            # Query each series individually so we can start after its own max_date.
            total = 0
            for sid in c.series_ids:
                latest = max_economic_date(engine, sid)
                sid_start = latest + timedelta(days=1) if latest else start
                if end is not None and sid_start > end:
                    log.info("economic_series_up_to_date", series_id=sid, latest=str(sid_start))
                    continue
                log.info("economic_fetching", series_id=sid, start=sid_start.isoformat())
                obs = FredEconomicConnector(series_ids=[sid]).fetch(start=sid_start, end=end)
                total += upsert_economic(engine, obs)
            rows = total
        else:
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
    parser.add_argument("--incremental", action="store_true",
                        help="fetch only rows after the latest stored date per symbol/series")
    parser.add_argument("--log-level", default="INFO")
    args = parser.parse_args()

    configure_logging(args.log_level)
    symbols, default_start = load_symbols(args.config, args.symbols)
    start = date.fromisoformat(args.start) if args.start else default_start
    end = date.fromisoformat(args.end) if args.end else None

    engine = get_engine()
    ensure_schema(engine)

    sources = (
        ["market", "news", "fundamentals", "economic"]
        if args.source == "all" else [args.source]
    )
    for src in sources:
        if src == "market":
            n = run_market(engine, symbols, start, end, incremental=args.incremental)
        elif src == "news":
            n = run_news(engine, symbols, start, end, args.provider, incremental=args.incremental)
        elif src == "fundamentals":
            n = run_fundamentals(engine, symbols, incremental=args.incremental)
        else:
            n = run_economic(engine, start, end, incremental=args.incremental)
        log.info("source_done", source=src, rows=n)

    return 0


if __name__ == "__main__":
    sys.exit(main())
