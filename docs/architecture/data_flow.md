# OpenQuant — Data Flow

## 1. Market data flow (the spine)

```mermaid
flowchart LR
    A[Market API] -->|fetch OHLCV| B[ingestion.market]
    B -->|Pydantic validate| C[Bronze: raw JSON/Parquet]
    C -->|Polars clean, UTC, dedup| D[Silver: prices.parquet]
    D -->|Spark job| E[Gold: daily_returns, indicators]
    D -->|Timescale| F[prices hypertable]
    E -->|dbt| G[fact_stock_prices]
    G -->|FastAPI| H["/api/v1/stocks/{sym}/prices"]
    G -->|Superset| I[Market Overview dashboard]
    G -->|ML| J[Feature engineering]
    J -->|XGBoost| K[predictions]
    K -->|FastAPI| L["/api/v1/stocks/{sym}/predictions"]
2. News → sentiment → price relationship















3. Economic / fundamental flow









4. Streaming path (Phase 3)













5. Backtest and portfolio flow











6. AI research assistant flow (Phase 11)
7. Data contracts (key tables)
Table	Grain	Key columns	Source phase
raw_prices	symbol × timestamp	symbol, ts, ohlcv, source	1
prices (Silver)	symbol × date	symbol, date, close, adj_close	2
daily_returns (Gold)	symbol × date	symbol, date, ret_1d, ret_cum	2
sentiment_scores (Gold)	article × ticker	article_id, ticker, polarity, confidence	5
predictions (Gold)	symbol × date × model	symbol, date, model, prob_up, pred	6
backtest_runs	run_id	strategy, metrics JSON, period	7
feature_definitions	feature_name	name, dtype, source, available_at	8
