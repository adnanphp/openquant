with source as (
    select * from {{ source('nlp', 'sentiment_scores') }}
)
select
    external_id,
    symbol,
    published_at,
    source,
    title,
    label,
    polarity,
    confidence,
    tickers
from source
