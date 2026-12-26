
  create view "openquant"."analytics_staging"."stg_news__dbt_tmp"
    
    
  as (
    with source as (
    select * from "openquant"."public"."raw_news"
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
  );