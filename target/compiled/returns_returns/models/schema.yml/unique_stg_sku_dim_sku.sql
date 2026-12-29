
    
    

select
    sku as unique_field,
    count(*) as n_records

from "lake"."returns_demo_staging"."stg_sku_dim"
where sku is not null
group by sku
having count(*) > 1


