"""Sentiment: per-symbol time series."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text

from openquant.api.deps import cache_get, get_db_engine
from openquant.api.schemas import SentimentOut

router = APIRouter(prefix="/sentiment", tags=["sentiment"])


@router.get("/{symbol}", response_model=list[SentimentOut])
async def get_sentiment(symbol: str, limit: int = 50, cached=Depends(cache_get)):
    if cached:
        return cached
    engine = get_db_engine()
    with engine.connect() as conn:
        rows = conn.execute(
            text(
                "SELECT external_id, symbol, published_at::text, label, polarity, confidence "
                "FROM public.sentiment_scores WHERE symbol = :s "
                "ORDER BY published_at DESC LIMIT :l"
            ),
            {"s": symbol.upper(), "l": min(limit, 500)},
        ).fetchall()
    if not rows:
        raise HTTPException(status_code=404, detail=f"No sentiment for {symbol}")
    return [
        SentimentOut(
            external_id=r[0],
            symbol=r[1],
            published_at=r[2],
            label=r[3],
            polarity=r[4],
            confidence=r[5],
        )
        for r in rows
    ]
