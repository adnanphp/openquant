
  
    

  create  table "openquant"."analytics_marts"."dim_company__dbt_tmp"
  
  
    as
  
  (
    -- Dimension: one row per company (latest fundamentals snapshot).
-- raw_fundamentals is a snapshot table (multiple dates per symbol),
-- so we pick the most recent snapshot_date per symbol.
with latest as (
    select
        symbol,
        sector,
        industry,
        market_cap,
        trailing_pe,
        forward_pe,
        profit_margin,
        debt_to_equity,
        snapshot_date,
        row_number() over (
            partition by symbol
            order by snapshot_date desc
        ) as rn
    from "openquant"."public"."raw_fundamentals"
)
select
    symbol,
    sector,
    industry,
    market_cap,
    trailing_pe,
    forward_pe,
    profit_margin,
    debt_to_equity,
    snapshot_date
from latest
where rn = 1
  );
  