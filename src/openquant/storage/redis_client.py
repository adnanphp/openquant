"""Redis cache helpers."""

from __future__ import annotations

import json
from typing import Any

import redis

from openquant.shared.config import get_settings


def get_redis() -> redis.Redis:
    return redis.from_url(get_settings().redis_url, decode_responses=True)


def cache_set(key: str, value: dict[str, Any], ttl: int = 300) -> None:
    get_redis().setex(key, ttl, json.dumps(value, default=str))


def cache_get(key: str) -> dict[str, Any] | None:
    raw = get_redis().get(key)
    return json.loads(raw) if raw else None
