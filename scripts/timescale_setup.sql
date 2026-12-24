-- TimescaleDB setup for OpenQuant Phase 2
-- Run once: docker exec -i openquant-pg psql -U openquant -d openquant < scripts/timescale_setup.sql

CREATE EXTENSION IF NOT EXISTS timescaledb;

-- Time-series prices table (separate from raw_prices: this is the hypertable)
CREATE TABLE IF NOT EXISTS prices_ts (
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

SELECT create_hypertable('prices_ts', 'ts', if_not_exists => TRUE);

-- Continuous aggregate: daily close series
CREATE MATERIALIZED VIEW IF NOT EXISTS daily_close_ts
WITH (timescaledb.continuous) AS
SELECT
    symbol,
    time_bucket('1 day', ts) AS day,
    first(close, ts) AS open_day,
    last(close, ts)  AS close_day
FROM prices_ts
GROUP BY symbol, time_bucket('1 day', ts);

-- Populate prices_ts from raw_prices (treat trade_date as midnight UTC)
INSERT INTO prices_ts (symbol, ts, open, high, low, close, adj_close, volume)
SELECT
    symbol,
    trade_date::timestamp AT TIME ZONE 'UTC',
    open, high, low, close, adj_close, volume
FROM raw_prices
ON CONFLICT (symbol, ts) DO NOTHING;
