
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    



select symbol
from "openquant"."analytics_marts"."dim_company"
where symbol is null



  
  
      
    ) dbt_internal_test