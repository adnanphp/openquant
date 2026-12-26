with source as (
    select * from "openquant"."public"."sentiment_scores"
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