with prices as (
    select * from {{ ref('stg_prices') }}
),
returns as (
    select * from {{ ref('int_returns') }}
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
