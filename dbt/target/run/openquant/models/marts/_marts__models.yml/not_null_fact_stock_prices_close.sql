
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    



select close
from "openquant"."analytics_marts"."fact_stock_prices"
where close is null



  
  
      
    ) dbt_internal_test