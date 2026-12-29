"""pgvector store: document chunks + embeddings for RAG retrieval."""

from __future__ import annotations

from pgvector.psycopg import register_vector
from psycopg import connect
from sentence_transformers import SentenceTransformer

from openquant.assistant.config import AssistantSettings, get_assistant_settings
from openquant.shared.logging import get_logger

log = get_logger(__name__)

SCHEMA_SQL = """
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS knowledge_chunks (
    id              BIGSERIAL PRIMARY KEY,
    source_type     VARCHAR(32) NOT NULL,
    source_id       VARCHAR(128) NOT NULL,
    symbol          VARCHAR(16),
    title           TEXT,
    content         TEXT NOT NULL,
    source_url      TEXT,
    published_at    TIMESTAMPTZ,
    content_hash    VARCHAR(64),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (source_type, source_id, content_hash)
);

ALTER TABLE knowledge_chunks ADD COLUMN IF NOT EXISTS embedding vector(384);

CREATE INDEX IF NOT EXISTS ix_knowledge_embedding
ON knowledge_chunks USING hnsw (embedding vector_cosine_ops)
WITH (m = 16, ef_construction = 64);

CREATE INDEX IF NOT EXISTS ix_knowledge_symbol ON knowledge_chunks (symbol);
"""


def _pgvector_conn(cfg: AssistantSettings):
    conn = connect(
        host=cfg.pgvector_host,
        port=cfg.pgvector_port,
        user=cfg.pgvector_user,
        password=cfg.pgvector_password,
        dbname=cfg.pgvector_db,
        autocommit=True,
    )
    register_vector(conn)
    return conn


def ensure_schema() -> None:
    cfg = get_assistant_settings()
    with _pgvector_conn(cfg) as conn, conn.cursor() as cur:
        cur.execute(SCHEMA_SQL)
    log.info("pgvector_schema_ensured")


def _embedder() -> SentenceTransformer:
    cfg = get_assistant_settings()
    return SentenceTransformer(cfg.embedding_model)


def chunk_text(text: str, size: int = 500, overlap: int = 50) -> list[str]:
    if not text:
        return []
    chunks: list[str] = []
    start = 0
    while start < len(text):
        end = start + size
        chunks.append(text[start:end])
        if end >= len(text):
            break
        start = end - overlap
    return chunks


def index_documents(docs: list[dict]) -> int:
    import hashlib

    cfg = get_assistant_settings()
    model = _embedder()
    conn = _pgvector_conn(cfg)

    inserted = 0
    with conn.cursor() as cur:
        for doc in docs:
            content = doc.get("content") or ""
            for chunk in chunk_text(content, cfg.chunk_size, cfg.chunk_overlap):
                h = hashlib.sha256(chunk.encode()).hexdigest()
                emb = model.encode(chunk, normalize_embeddings=True).tolist()
                cur.execute(
                    """
                    INSERT INTO knowledge_chunks
                        (source_type, source_id, symbol, title, content,
                         source_url, published_at, content_hash, embedding)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (source_type, source_id, content_hash) DO NOTHING
                    """,
                    (
                        doc["source_type"],
                        doc["source_id"],
                        doc.get("symbol"),
                        doc.get("title"),
                        chunk,
                        doc.get("source_url"),
                        doc.get("published_at"),
                        h,
                        emb,
                    ),
                )
                inserted += cur.rowcount or 0
    log.info("knowledge_indexed", chunks=inserted)
    return inserted


def semantic_search(query: str, top_k: int | None = None, symbol: str | None = None) -> list[dict]:
    cfg = get_assistant_settings()
    k = top_k or cfg.top_k
    model = _embedder()
    qvec = model.encode(query, normalize_embeddings=True).tolist()

    conn = _pgvector_conn(cfg)
    with conn.cursor() as cur:
        if symbol:
            cur.execute(
                """
                SELECT id, source_type, source_id, symbol, title, content,
                       source_url, published_at,
                       1 - (embedding <=> %s::vector) AS score
                FROM knowledge_chunks
                WHERE symbol = %s
                ORDER BY embedding <=> %s::vector
                LIMIT %s
                """,
                (qvec, symbol.upper(), qvec, k),
            )
        else:
            cur.execute(
                """
                SELECT id, source_type, source_id, symbol, title, content,
                       source_url, published_at,
                       1 - (embedding <=> %s::vector) AS score
                FROM knowledge_chunks
                ORDER BY embedding <=> %s::vector
                LIMIT %s
                """,
                (qvec, qvec, k),
            )
        rows = cur.fetchall()

    results = []
    for r in rows:
        results.append(
            {
                "id": r[0],
                "source_type": r[1],
                "source_id": r[2],
                "symbol": r[3],
                "title": r[4],
                "content": r[5],
                "source_url": r[6],
                "published_at": r[7].isoformat() if r[7] else None,
                "score": float(r[8]),
            }
        )
    log.info("semantic_search", query=query[:60], results=len(results))
    return results
