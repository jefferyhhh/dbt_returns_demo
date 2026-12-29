
  
  create view "lake"."returns_demo_staging"."stg_style_revision__dbt_tmp" as (
    -- stg_style_revision：款式改版记录标准化
-- 数据源：dbt_returns/seeds/style_revision.csv（人工维护，不入数据库）
-- 由 dbt seed 加载为 seeds.style_revision 表

with src as (
    select * from "lake"."returns_demo_seeds"."style_revision"
),

renamed as (
    select
        cast(style_code as varchar)        as style_code,
        cast(revision_date as date)         as revision_date,
        cast(revision_action as varchar)    as revision_action
    from src
    where style_code is not null
      and style_code not like 'EXAMPLE-%'   -- 过滤示例行
)

select * from renamed
  );
