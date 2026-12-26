
  create view "openquant"."analytics_staging"."stg_sentiment__dbt_tmp"
    
    
  as (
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
  );