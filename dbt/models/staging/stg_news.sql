with source as (
    select * from {{ source('raw', 'raw_news') }}
)
select
    external_id,
    symbol,
    published_at,
    source,
    title,
    url,
    summary,
    ingested_at
from source
