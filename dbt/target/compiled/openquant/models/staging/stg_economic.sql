with source as (
    select * from "openquant"."public"."raw_economic"
)
select
    series_id,
    observation_date,
    value,
    source,
    ingested_at
from source
where value is not null