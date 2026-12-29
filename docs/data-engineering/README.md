# Data Engineering

## Ingestion (Phase 1)
- `src/openquant/ingestion/` — market (yfinance), news (Finnhub + RSS), fundamentals, economic (FRED)
- Pydantic models, retry with exponential backoff, idempotent upsert, audit table (`ingestion_runs`)
- Incremental ingestion: per-symbol `max_trade_date` + 1 day

## Lakehouse (Phase 2)
- Bronze (MinIO Parquet) → Silver (cleaned Parquet) → Gold (Delta on MinIO)
- TimescaleDB hypertable `prices_ts` + continuous aggregate `daily_close_ts`
- Redis cache for hot queries
- Data quality reports

## Distributed processing (Phase 3)
- Spark batch: `spark_jobs/feature_engineering.py` → Delta Gold on MinIO
- Kafka KRaft: `market-prices` topic → producer → consumer → Postgres `streaming_prices`
- Airflow DAG `openquant_daily_pipeline`: ingest → lakehouse → spark_batch

## Data contracts (Phase 15)
- `src/openquant/advanced/contracts.py` — schema + freshness + owner
- `/api/v1/contracts` — validates Gold marts

## Key files
- `ingestion/{market,news,fundamentals,economic}.py`
- `lakehouse/{bronze,silver,gold}.py`
- `spark_jobs/feature_engineering.py`
- `dags/daily_pipeline.py`
- `scripts/ingest.py`, `scripts/run_lakehouse.py`
