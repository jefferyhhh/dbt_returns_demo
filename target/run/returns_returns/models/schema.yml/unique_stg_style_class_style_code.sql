
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    

select
    style_code as unique_field,
    count(*) as n_records

from "lake"."returns_demo_staging"."stg_style_class"
where style_code is not null
group by style_code
having count(*) > 1



  
  
      
    ) dbt_internal_test