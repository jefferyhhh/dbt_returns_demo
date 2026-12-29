
  
  create view "lake"."returns_demo_staging"."stg_day_sales__dbt_tmp" as (
    -- stg_day_sales：日销标准化
-- 数据源：raw.day_sales_count（由 ingest_mysql.py 构建，已去重 + 派生 style_code）
-- 款号字段：style_code

with src as (
    select * from "lake"."raw_returns_demo"."day_sales_count"
),

renamed as (
    select
        cast(src_id             as bigint)   as src_id,
        cast(src_table          as varchar)  as src_table,
        cast(sku                as varchar)  as sku,
        cast(root_sku           as varchar)  as root_sku,
        cast(new_sku_code       as varchar)  as new_sku_code,
        cast(purchases_date     as date)    as purchases_date,
        cast(purchases_number   as varchar)  as purchases_number,
        cast(purchases_quantity as integer)  as purchases_quantity,
        cast(return_quantity    as integer)  as return_quantity,
        cast(style_code         as varchar)  as style_code,
        cast(size_code          as varchar)  as size_code,
        cast(color_code         as varchar)  as color_code,
        cast(fabric_color       as varchar)  as fabric_color,
        cast(fabric_type        as varchar)  as fabric_type,
        cast(is_suit            as varchar)  as is_suit,
        cast(three_class        as varchar)  as three_class,
        cast(shop_code          as varchar)  as shop_code,
        cast(deleted            as boolean)  as deleted,
        cast(last_modified_time as timestamp) as last_modified_time,
        cast(etl_loaded_at      as timestamp) as etl_loaded_at
    from src
)

select * from renamed
  );
