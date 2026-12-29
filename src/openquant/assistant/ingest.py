"""Ingest news articles into the pgvector knowledge store."""

from __future__ import annotations

from sqlalchemy import text

from openquant.assistant.vector_store import ensure_schema, index_documents
from openquant.shared.logging import get_logger
from openquant.storage.postgres import get_engine

log = get_logger(__name__)


def ingest_news(limit: int | None = None) -> int:
    ensure_schema()
    engine = get_engine()
    sql = (
        "SELECT external_id, symbol, title, summary, url, published_at, source "
        "FROM raw_news WHERE summary IS NOT NULL ORDER BY published_at DESC"
    )
    if limit:
        sql += f" LIMIT {int(limit)}"
    with engine.connect() as conn:
        rows = conn.execute(text(sql)).fetchall()

    docs = []
    for r in rows:
        content = f"{r[2] or ''}. {r[3] or ''}".strip()
        if not content:
            continue
        docs.append(
            {
                "source_type": "news",
                "source_id": str(r[0]),
                "symbol": r[1],
                "title": r[2],
                "content": content,
                "source_url": r[4],
                "published_at": r[5],
            }
        )
    n = index_documents(docs)
    log.info("news_ingested", articles=len(docs), chunks=n)
    return n


if __name__ == "__main__":
    import sys

    lim = int(sys.argv[1]) if len(sys.argv) > 1 else None
    print("indexed chunks:", ingest_news(limit=lim))
