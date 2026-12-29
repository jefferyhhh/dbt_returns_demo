
  
  create view "lake"."returns_demo_staging"."stg_return_report__dbt_tmp" as (
    -- stg_return_report：退货明细标准化
-- 数据源：raw.return_report（由 ingest_mysql.py 构建，已去重 + 派生 style/color/size/three_class）
-- 款号字段：style（来自 sku_dim 命中或 sku 解析兜底）

with src as (
    select * from "lake"."raw_returns_demo"."return_report"
),

renamed as (
    select
        cast(src_id              as bigint)   as src_id,
        cast(src_table           as varchar)  as src_table,
        cast(return_date         as varchar)  as return_date_str,
        cast(order_id            as varchar)  as order_id,
        cast(sku                 as varchar)  as sku,
        cast(asin                as varchar)  as asin,
        cast(fnsku               as varchar)  as fnsku,
        cast(product_name        as varchar)  as product_name,
        cast(quantity            as integer)  as quantity,
        cast(fulfillment_center_id as varchar) as fulfillment_center_id,
        cast(detailed_disposition as varchar) as detailed_disposition,
        cast(reason              as varchar)  as reason,
        cast(status              as varchar)  as status,
        cast(license_plate_number as varchar) as license_plate_number,
        cast(customer_comments   as varchar) as customer_comments,
        cast(deal_purchase_date  as date)    as deal_purchase_date,
        cast(deal_return_date    as date)    as deal_return_date,
        -- 退货日期：优先 deal_return_date，回退 return_date_str 解析
        coalesce(cast(deal_return_date as date),
                 try_cast(return_date as date)) as return_date_dt,
        cast(shop_code           as varchar)  as shop_code,
        cast(deleted             as boolean)  as deleted,
        cast(create_time         as timestamp) as create_time,
        cast(last_modified_time  as timestamp) as last_modified_time,
        cast(style               as varchar)  as style,
        cast(color               as varchar)  as color,
        cast(size                as varchar)  as size_code,
        cast(three_class         as varchar)  as three_class,
        cast(etl_loaded_at       as timestamp) as etl_loaded_at
    from src
)

select * from renamed
  );
