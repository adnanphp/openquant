
  
    

  create  table "openquant"."analytics_marts"."fact_stock_prices__dbt_tmp"
  
  
    as
  
  (
    with  __dbt__cte__int_returns as (
with prices as (
    select * from "openquant"."analytics_staging"."stg_prices"
)
select
    symbol,
    trade_date,
    close,
    adj_close,
    volume,
    close / lag(close) over (partition by symbol order by trade_date) - 1 as ret_1d,
    adj_close / lag(adj_close) over (partition by symbol order by trade_date) - 1 as adj_ret_1d
from prices
), prices as (
    select * from "openquant"."analytics_staging"."stg_prices"
),
returns as (
    select * from __dbt__cte__int_returns
)
select
    p.symbol,
    p.trade_date,
    p.open,
    p.high,
    p.low,
    p.close,
    p.adj_close,
    p.volume,
    r.ret_1d,
    r.adj_ret_1d
from prices p
left join returns r
    on p.symbol = r.symbol and p.trade_date = r.trade_date
  );
  