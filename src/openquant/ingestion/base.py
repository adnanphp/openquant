"""Base connector + retry/backoff helpers.

All connectors inherit from BaseConnector and implement fetch().
Retry logic handles Yahoo's undocumented, IP-based rate limits.
"""

from __future__ import annotations

import random
import time
from abc import ABC, abstractmethod
from collections.abc import Callable
from datetime import date
from typing import Any, TypeVar

from openquant.shared.logging import get_logger

log = get_logger(__name__)

T = TypeVar("T")


def is_rate_limit_error(exc: BaseException) -> bool:
    """Match rate-limit errors by class name (yfinance moves the module path)."""
    return "RateLimit" in type(exc).__name__ or "429" in str(exc)


def retry_with_backoff(
    fn: Callable[[], T],
    *,
    max_retries: int = 3,
    base_backoff: float = 5.0,
    label: str = "call",
) -> T:
    """Run fn with jittered exponential backoff on rate-limit errors.

    Non-rate-limit exceptions propagate immediately.
    """
    last_exc: BaseException | None = None
    for attempt in range(max_retries + 1):
        try:
            return fn()
        except Exception as exc:  # noqa: BLE001 — re-raised below or retried
            last_exc = exc
            if is_rate_limit_error(exc) and attempt < max_retries:
                sleep_for = base_backoff * (2**attempt) + random.uniform(0, 0.75)
                log.warning(
                    "rate_limited_retry",
                    label=label,
                    attempt=attempt + 1,
                    sleep_seconds=round(sleep_for, 2),
                )
                time.sleep(sleep_for)
                continue
            raise
    raise last_exc  # type: ignore[misc]


class BaseConnector(ABC):
    """Every data connector implements fetch()."""

    name: str = "base"

    @abstractmethod
    def fetch(
        self,
        symbols: list[str] | None = None,
        start: date | None = None,
        end: date | None = None,
    ) -> list[dict[str, Any]]:
        """Return raw records (dicts) for the given symbols/date range."""
        raise NotImplementedError
