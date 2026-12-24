# ADR-0003: Batch first; streaming introduced in Phase 3

- Status: Accepted

## Context
Daily OHLCV, news and fundamentals are naturally batch. Kafka/Spark
Streaming are in the roadmap but have no Phase 1–2 use case.

## Decision
- Phases 1–2: scheduled batch ingestion (cron, later Airflow).
- Phase 3: introduce Kafka + Spark Structured Streaming **for a specific
  live panel** (minute-level price + news sentiment stream). Spark batch
  is used for large feature engineering across symbols/years.
- Justify each streaming component in an ADR addendum when introduced.

## Consequences
+ Simpler early phases.
+ Kafka has a genuine purpose when it arrives.
- Streaming skills are demonstrated later, not first.
