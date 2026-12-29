
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    



select style_code
from "lake"."returns_demo_staging"."stg_style_class"
where style_code is null



  
  
      
    ) dbt_internal_test