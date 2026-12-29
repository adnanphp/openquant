"""End-to-end NLP pipeline: news -> sentiment + entities + embeddings -> OpenSearch + Postgres."""

from __future__ import annotations

import io

import polars as pl
from sqlalchemy import (
    BigInteger,
    Column,
    DateTime,
    Float,
    MetaData,
    String,
    Table,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import insert

from openquant.nlp.config import NLPConfig
from openquant.nlp.embeddings import NewsEmbedder
from openquant.nlp.entities import FinancialEntityExtractor
from openquant.nlp.opensearch_index import bulk_index, ensure_index, get_client
from openquant.nlp.sentiment import FinBERTSentiment
from openquant.shared.logging import get_logger
from openquant.storage.minio_client import SILVER, get_minio_client
from openquant.storage.postgres import get_engine

log = get_logger(__name__)

# Gold sentiment table (in the openquant Postgres, public schema for now;
# dbt will model it into analytics_marts later)
metadata = MetaData()

sentiment_scores = Table(
    "sentiment_scores",
    metadata,
    Column("id", BigInteger, primary_key=True, autoincrement=True),
    Column("external_id", String(128), nullable=False),
    Column("symbol", String(16)),
    Column("published_at", DateTime(timezone=True), nullable=False),
    Column("source", String(64), nullable=False),
    Column("title", Text, nullable=False),
    Column("label", String(16), nullable=False),
    Column("polarity", Float, nullable=False),
    Column("positive", Float, nullable=False),
    Column("negative", Float, nullable=False),
    Column("neutral", Float, nullable=False),
    Column("confidence", Float, nullable=False),
    Column("tickers", Text),  # JSON list of tickers
    Column("entities", Text),  # JSON list of entities
    UniqueConstraint("external_id", name="uq_sentiment_external_id"),
)


def _read_silver_news() -> pl.DataFrame:
    client = get_minio_client()
    resp = client.get_object(SILVER, "news/news.parquet")
    try:
        return pl.read_parquet(io.BytesIO(resp.read()))
    finally:
        resp.close()
        resp.release_conn()


def run_nlp_pipeline(limit: int | None = None) -> int:
    cfg = NLPConfig()
    df = _read_silver_news()
    if limit:
        df = df.head(limit)
    log.info("nlp_input_rows", rows=len(df))

    finbert = FinBERTSentiment(cfg)
    extractor = FinancialEntityExtractor(cfg)
    embedder = NewsEmbedder(cfg)

    # Score each article
    records = []
    for row in df.iter_rows(named=True):
        text = f"{row.get('title', '')}. {row.get('summary', '') or ''}".strip()
        sent = finbert.score(text)
        ent = extractor.extract(text)
        records.append({**row, "sentiment": sent, "entities": ent})

    # Embeddings (batch)
    texts = [f"{r.get('title', '')}. {r.get('summary', '') or ''}" for r in records]
    embeddings = embedder.embed(texts)

    # Build OpenSearch docs
    os_docs = []
    for rec, emb in zip(records, embeddings, strict=False):
        os_docs.append(
            {
                "external_id": rec["external_id"],
                "symbol": rec.get("symbol"),
                "published_at": rec["published_at"].isoformat()
                if hasattr(rec["published_at"], "isoformat")
                else str(rec["published_at"]),
                "source": rec["source"],
                "title": rec["title"],
                "summary": rec.get("summary"),
                "url": rec.get("url"),
                "embedding": emb,
                "sentiment_label": rec["sentiment"]["label"],
                "sentiment_polarity": rec["sentiment"]["polarity"],
            }
        )

    client = get_client(cfg)
    ensure_index(client, cfg)
    indexed = bulk_index(client, os_docs, cfg)

    # Write sentiment to Postgres (upsert on external_id)
    engine = get_engine()
    metadata.create_all(engine)
    __import__("datetime").datetime.now(__import__("datetime").UTC)
    payload = [
        {
            "external_id": rec["external_id"],
            "symbol": rec.get("symbol"),
            "published_at": rec["published_at"],
            "source": rec["source"],
            "title": rec["title"],
            "label": rec["sentiment"]["label"],
            "polarity": rec["sentiment"]["polarity"],
            "positive": rec["sentiment"]["positive"],
            "negative": rec["sentiment"]["negative"],
            "neutral": rec["sentiment"]["neutral"],
            "confidence": rec["sentiment"]["confidence"],
            "tickers": __import__("json").dumps(rec["entities"]["tickers"]),
            "entities": __import__("json").dumps(rec["entities"]["entities"]),
        }
        for rec in records
    ]
    stmt = insert(sentiment_scores).values(payload)
    stmt = stmt.on_conflict_do_update(
        index_elements=["external_id"],
        set_={
            "label": stmt.excluded.label,
            "polarity": stmt.excluded.polarity,
            "positive": stmt.excluded.positive,
            "negative": stmt.excluded.negative,
            "neutral": stmt.excluded.neutral,
            "confidence": stmt.excluded.confidence,
            "tickers": stmt.excluded.tickers,
            "entities": stmt.excluded.entities,
        },
    )
    with engine.begin() as conn:
        conn.execute(stmt)

    log.info("nlp_done", indexed=indexed, sentiment_rows=len(payload))
    return len(payload)


if __name__ == "__main__":
    import sys

    n = int(sys.argv[1]) if len(sys.argv) > 1 else None
    print("processed:", run_nlp_pipeline(limit=n))
