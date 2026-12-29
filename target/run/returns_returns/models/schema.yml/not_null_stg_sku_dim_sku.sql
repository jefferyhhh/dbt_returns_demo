
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    



select sku
from "lake"."returns_demo_staging"."stg_sku_dim"
where sku is null



  
  
      
    ) dbt_internal_test