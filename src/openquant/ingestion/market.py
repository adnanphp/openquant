"""yfinance market-data connector.

CRITICAL: yfinance defaults changed in Dec 2024.
  - auto_adjust=True is now the hard default (no Adj Close column)
  - multi_level_index=True means even 1 ticker returns MultiIndex columns
We pass both explicitly so results never depend on the installed version.
See ADR-0008.
"""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pandas as pd
import yfinance as yf

from openquant.ingestion.base import BaseConnector, retry_with_backoff
from openquant.ingestion.models import CorporateAction, PriceBar
from openquant.shared.logging import get_logger

log = get_logger(__name__)


class YFinanceMarketConnector(BaseConnector):
    name = "yfinance_market"

    def __init__(self, *, auto_adjust: bool = False, threads: bool = True) -> None:
        self.auto_adjust = auto_adjust
        self.threads = threads

    def fetch(
        self,
        symbols: list[str] | None = None,
        start: date | None = None,
        end: date | None = None,
    ) -> list[dict[str, Any]]:
        if not symbols:
            raise ValueError("symbols is required for market ingestion")
        start_s = start.isoformat() if start else "2018-01-01"
        end_s = end.isoformat() if end else date.today().isoformat()

        def _download() -> pd.DataFrame:
            return yf.download(
                tickers=symbols,
                start=start_s,
                end=end_s,
                interval="1d",
                auto_adjust=self.auto_adjust,   # explicit — do NOT rely on default
                multi_level_index=False,        # flat columns even for 1 ticker
                threads=self.threads,
                progress=False,
                actions=True,                   # include Dividends + Stock Splits
            )

        df = retry_with_backoff(_download, label="yf.download")
        if df is None or df.empty:
            log.warning("no_data_returned", symbols=symbols, start=start_s, end=end_s)
            return []

        return self._rows_from_frame(df, symbols)

    def _rows_from_frame(
        self, df: pd.DataFrame, symbols: list[str]
    ) -> list[dict[str, Any]]:
        """Flatten yfinance DataFrame into raw row dicts.

        With multi_level_index=False and multiple tickers, yfinance returns
        column names like 'Close' only when one ticker; with multiple tickers
        it returns MultiIndex ('Close','AAPL') despite the flag in some
        versions. Handle both shapes defensively.
        """
        rows: list[dict[str, Any]] = []
        is_multi = isinstance(df.columns, pd.MultiIndex)

        if is_multi:
            # columns: (field, ticker)
            for ticker in symbols:
                if ticker not in df.columns.get_level_values(1):
                    continue
                sub = df.xs(ticker, axis=1, level=1)
                rows.extend(self._frame_to_dicts(sub, ticker))
        else:
            # single ticker, flat columns
            rows.extend(self._frame_to_dicts(df, symbols[0]))
        return rows

    def _frame_to_dicts(self, sub: pd.DataFrame, symbol: str) -> list[dict[str, Any]]:
        out: list[dict[str, Any]] = []
        for idx, row in sub.iterrows():
            trade_date = idx.date() if hasattr(idx, "date") else idx
            bar = PriceBar(
                symbol=symbol,
                trade_date=trade_date,
                open=_to_decimal(row.get("Open")),
                high=_to_decimal(row.get("High")),
                low=_to_decimal(row.get("Low")),
                close=_to_decimal(row.get("Close")),
                adj_close=_to_decimal(row.get("Adj Close")),
                volume=_to_int(row.get("Volume")),
                source="yfinance",
            )
            out.append(bar.model_dump(mode="json"))
        return out

    def fetch_corporate_actions(
        self, symbols: list[str], start: date | None = None, end: date | None = None
    ) -> list[dict[str, Any]]:
        """Fetch splits and dividends for each symbol via Ticker.actions."""
        actions: list[dict[str, Any]] = []
        for sym in symbols:
            def _get(s: str = sym) -> pd.DataFrame:
                return yf.Ticker(s).actions

            try:
                df = retry_with_backoff(_get, label=f"yf.actions.{sym}")
            except Exception as exc:  # noqa: BLE001
                log.warning("actions_fetch_failed", symbol=sym, error=str(exc))
                continue
            if df is None or df.empty:
                continue
            for idx, row in df.iterrows():
                action_date = idx.date() if hasattr(idx, "date") else idx
                if start and action_date < start:
                    continue
                if end and action_date > end:
                    continue
                splits = row.get("Stock Splits", 0) or 0
                divs = row.get("Dividends", 0) or 0
                if splits and float(splits) != 0:
                    actions.append(
                        CorporateAction(
                            symbol=sym,
                            action_date=action_date,
                            action_type="split",
                            value=Decimal(str(splits)),
                        ).model_dump(mode="json")
                    )
                if divs and float(divs) != 0:
                    actions.append(
                        CorporateAction(
                            symbol=sym,
                            action_date=action_date,
                            action_type="dividend",
                            value=Decimal(str(divs)),
                        ).model_dump(mode="json")
                    )
        return actions


def _to_decimal(v: Any) -> Decimal | None:
    if v is None:
        return None
    try:
        f = float(v)
        if pd.isna(f):
            return None
        return Decimal(str(round(f, 6)))
    except (TypeError, ValueError):
        return None


def _to_int(v: Any) -> int | None:
    if v is None:
        return None
    try:
        f = float(v)
        if pd.isna(f):
            return None
        return int(f)
    except (TypeError, ValueError):
        return None
