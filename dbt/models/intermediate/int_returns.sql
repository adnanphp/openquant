with prices as (
    select * from {{ ref('stg_prices') }}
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
