
  
  create view "lake"."returns_demo_staging"."stg_style_class__dbt_tmp" as (
    -- stg_style_class：款号维度标准化（直通，仅 cast）
-- 数据源：raw.style_class（由 ingest_mysql.py 从 biz_style_class 去重构建）

with src as (
    select * from "lake"."raw_returns_demo"."style_class"
),

renamed as (
    select
        cast(style_code as varchar) as style_code,
        cast(is_do_good as varchar) as is_do_good
    from src
)

select * from renamed
  );
