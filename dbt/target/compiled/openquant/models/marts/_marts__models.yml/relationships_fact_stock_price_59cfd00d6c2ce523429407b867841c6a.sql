
    
    

with child as (
    select symbol as from_field
    from "openquant"."analytics_marts"."fact_stock_prices"
    where symbol is not null
),

parent as (
    select symbol as to_field
    from "openquant"."analytics_marts"."dim_company"
)

select
    from_field

from child
left join parent
    on child.from_field = parent.to_field

where parent.to_field is null


