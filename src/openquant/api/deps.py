"""Shared dependencies: DB engine, Redis cache, pagination."""

from __future__ import annotations

import contextlib
import json
from typing import Any

import redis
from fastapi import Request

from openquant.api.config import get_api_settings
from openquant.storage.postgres import get_engine

_redis_client: redis.Redis | None = None


def get_redis_client() -> redis.Redis:
    global _redis_client
    if _redis_client is None:
        s = get_api_settings()
        _redis_client = redis.from_url(s.redis_url, decode_responses=True)
    return _redis_client


def get_db_engine():
    return get_engine()


async def cache_get(request: Request) -> dict[str, Any] | None:
    """Check Redis for a cached response for this request path."""
    key = f"api:{request.url.path}:{request.url.query}"
    try:
        raw = get_redis_client().get(key)
        if raw:
            return json.loads(raw)
    except redis.RedisError:
        pass
    return None


def cache_set(request: Request, payload: dict[str, Any], ttl: int | None = None) -> None:
    key = f"api:{request.url.path}:{request.url.query}"
    ttl = ttl or get_api_settings().cache_ttl_seconds
    with contextlib.suppress(redis.RedisError):
        get_redis_client().setex(key, ttl, json.dumps(payload, default=str))
