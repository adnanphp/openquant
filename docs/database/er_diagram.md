# OpenQuant — Database ER Diagram

## 1. Dimensional model (target, Phase 4)

```mermaid
erDiagram
    dim_company {
        int company_id PK
        text symbol
        text name
        text sector
        text industry
        text exchange
        date ipo_date
    }
    dim_date {
        date date_key PK
        int year
        int quarter
        int month
        int day_of_week
        bool is_trading_day
    }
    dim_exchange {
        int exchange_id PK
        text code
        text name
        text timezone
    }
    dim_instrument {
        int instrument_id PK
        text symbol
        text asset_class
        int company_id FK
        int exchange_id FK
    }
    dim_sector {
        int sector_id PK
        text sector_name
        text parent_sector
    }

    fact_stock_prices {
        bigint id PK
        int instrument_id FK
        date date_key FK
        numeric open
        numeric high
        numeric low
        numeric close
        numeric adj_close
        bigint volume
        text source
    }
    fact_financial_news {
        bigint article_id PK
        timestamptz published_at
        text source
        text title
        text url
        text body
        text language
    }
    fact_sentiment {
        bigint id PK
        bigint article_id FK
        int instrument_id FK
        numeric polarity
        numeric confidence
        text label
        text model
        timestamptz scored_at
    }
    fact_company_fundamentals {
        bigint id PK
        int company_id FK
        date period_end
        numeric revenue
        numeric earnings
        numeric eps
        numeric pe_ratio
        numeric market_cap
        numeric debt_to_equity
    }
    fact_market_indicators {
        bigint id PK
        date date_key FK
        numeric fed_funds_rate
        numeric inflation_cpi
        numeric unemployment
        numeric gdp_growth
    }
    fact_model_predictions {
        bigint id PK
        int instrument_id FK
        date date_key FK
        text model_name
        text model_version
        numeric prob_up
        numeric pred_return
        text label
        timestamptz predicted_at
    }

    dim_company ||--o{ dim_instrument : "issues"
    dim_exchange ||--o{ dim_instrument : "lists"
    dim_sector ||--o{ dim_company : "classifies"
    dim_instrument ||--o{ fact_stock_prices : "has"
    dim_date ||--o{ fact_stock_prices : "on"
    dim_instrument ||--o{ fact_sentiment : "about"
    fact_financial_news ||--o{ fact_sentiment : "scored as"
    dim_company ||--o{ fact_company_fundamentals : "reports"
    dim_date ||--o{ fact_market_indicators : "on"
    dim_instrument ||--o{ fact_model_predictions : "for"
    dim_date ||--o{ fact_model_predictions : "on"
2. Operational tables (Phase 1+)




























































































3. Time-series storage (TimescaleDB, Phase 2)
sql
-- prices hypertable (Phase 2)
CREATE TABLE prices (
    symbol      TEXT        NOT NULL,
    ts          TIMESTAMPTZ NOT NULL,
    open        NUMERIC,
    high        NUMERIC,
    low         NUMERIC,
    close       NUMERIC,
    adj_close   NUMERIC,
    volume      BIGINT,
    PRIMARY KEY (symbol, ts)
);
SELECT create_hypertable('prices', 'ts');
CREATE INDEX ON prices (symbol, ts DESC);

-- continuous aggregate: daily returns
CREATE MATERIALIZED VIEW daily_returns
WITH (timescaledb.continuous) AS
SELECT symbol,
       time_bucket('1 day', ts) AS day,
       first(close, ts) AS open_day,
       last(close, ts) AS close_day
FROM prices
GROUP BY symbol, time_bucket('1 day', ts);
4. Naming conventions
Tables: snake_case, plural (fact_stock_prices)

Dimensions: dim_ prefix; facts: fact_ prefix

Timestamps: *_at (timestamptz), dates: *_date (date)

Booleans: is_*

Primary keys: <table>_id or id

Foreign keys: <referenced_table>_id

Bronze/Silver/Gold parity: Bronze raw_*, Silver stg_*/parquet,
Gold fact_*/dim_*
