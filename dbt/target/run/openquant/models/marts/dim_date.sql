
  
    

  create  table "openquant"."analytics_marts"."dim_date__dbt_tmp"
  
  
    as
  
  (
    with dates as (
    select distinct trade_date as date_day
    from "openquant"."analytics_staging"."stg_prices"
)
select
    date_day,
    extract(year from date_day) as year,
    extract(quarter from date_day) as quarter,
    extract(month from date_day) as month,
    extract(dow from date_day) as day_of_week,
    case when extract(dow from date_day) in (0, 6) then false else true end as is_trading_day
from dates
  );
  