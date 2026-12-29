
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    



select order_id
from "lake"."returns_demo_staging"."stg_return_report"
where order_id is null



  
  
      
    ) dbt_internal_test