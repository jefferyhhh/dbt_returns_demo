
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    



select purchases_date
from "lake"."returns_demo_staging"."stg_day_sales"
where purchases_date is null



  
  
      
    ) dbt_internal_test