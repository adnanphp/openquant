"""CLI: run the Phase 2 lakehouse build.

    python scripts/run_lakehouse.py --step all
    python scripts/run_lakehouse.py --step bronze
    python scripts/run_lakehouse.py --step silver
    python scripts/run_lakehouse.py --step gold
"""
from __future__ import annotations

import argparse
import sys

from openquant.lakehouse.bronze import (
    export_raw_economic_to_bronze,
    export_raw_fundamentals_to_bronze,
    export_raw_news_to_bronze,
    export_raw_prices_to_bronze,
)
from openquant.lakehouse.gold import build_gold_daily_returns, build_gold_indicators
from openquant.lakehouse.silver import (
    transform_economic_silver,
    transform_news_silver,
    transform_prices_silver,
)
from openquant.shared.logging import configure_logging, get_logger
from openquant.storage.minio_client import ensure_buckets

log = get_logger(__name__)


def main() -> int:
    parser = argparse.ArgumentParser(description="OpenQuant lakehouse build")
    parser.add_argument(
        "--step", default="all", choices=["all", "bronze", "silver", "gold"]
    )
    parser.add_argument("--log-level", default="INFO")
    args = parser.parse_args()

    configure_logging(args.log_level)
    ensure_buckets()

    if args.step in ("all", "bronze"):
        log.info("bronze_prices", rows=export_raw_prices_to_bronze())
        log.info("bronze_news", rows=export_raw_news_to_bronze())
        log.info("bronze_economic", rows=export_raw_economic_to_bronze())
        log.info("bronze_fundamentals", rows=export_raw_fundamentals_to_bronze())

    if args.step in ("all", "silver"):
        log.info("silver_prices", rows=len(transform_prices_silver()))
        log.info("silver_news", rows=len(transform_news_silver()))
        log.info("silver_economic", rows=len(transform_economic_silver()))

    if args.step in ("all", "gold"):
        log.info("gold_daily_returns", rows=build_gold_daily_returns())
        log.info("gold_indicators", rows=build_gold_indicators())

    return 0


if __name__ == "__main__":
    sys.exit(main())
