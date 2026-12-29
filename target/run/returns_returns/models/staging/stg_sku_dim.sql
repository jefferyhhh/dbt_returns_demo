
  
  create view "lake"."returns_demo_staging"."stg_sku_dim__dbt_tmp" as (
    -- stg_sku_dim：sku 维度标准化（直通，仅 cast）
-- 数据源：raw.sku_dim（由 ingest_mysql.py 从 day_sales_count 派生，一行一 sku）

with src as (
    select * from "lake"."raw_returns_demo"."sku_dim"
),

renamed as (
    select
        cast(sku          as varchar) as sku,
        cast(style_code   as varchar) as style_code,
        cast(size_code    as varchar) as size_code,
        cast(color_code   as varchar) as color_code,
        cast(fabric_color as varchar) as fabric_color,
        cast(fabric_type  as varchar) as fabric_type,
        cast(is_suit      as varchar) as is_suit,
        cast(three_class  as varchar) as three_class,
        cast(root_sku     as varchar) as root_sku
    from src
)

select * from renamed
  );
