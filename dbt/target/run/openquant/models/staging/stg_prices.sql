
  create view "openquant"."analytics_staging"."stg_prices__dbt_tmp"
    
    
  as (
    with source as (
    select * from "openquant"."public"."raw_prices"
)
select
    symbol,
    trade_date,
    open,
    high,
    low,
    close,
    adj_close,
    volume,
    source,
    ingested_at
from source
where close is not null
  );