with source as (
    select * from {{ source('raw', 'raw_prices') }}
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
