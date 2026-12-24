# ADR-0002: PostgreSQL + Parquet first; Delta/MinIO added in Phase 2

- Status: Accepted

## Context
The roadmap lists PostgreSQL, TimescaleDB, MinIO, Parquet, Delta Lake,
Redis and OpenSearch. Introducing all at Phase 1 obscures the real
learning goal (reliable ingestion + clean data).

## Decision
- Phase 1: PostgreSQL for operational/raw tables + Parquet files on local
  disk for bulk raw/silver.
- Phase 2: add MinIO (object store) and Delta Lake (Gold, ACID + time
  travel), TimescaleDB for the `prices` hypertable, Redis for cache.
- OpenSearch: deferred to Phase 5 (when NLP search exists).
- Every added store must have a named use case and a deliverable.

## Consequences
+ Clear incremental value per phase.
+ Easy to debug locally.
- Two storage idioms (SQL + files) until Delta arrives; documented in
  `data_flow.md`.
