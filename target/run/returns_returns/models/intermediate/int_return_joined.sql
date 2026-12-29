
  
  create view "lake"."returns_demo_intermediate"."int_return_joined__dbt_tmp" as (
    -- int_return_joined：退货明细宽表（简化版，不含改版 ASOF）
-- 一行一退货明细，附 is_do_good（款号是否 do_good）
-- 来源：stg_return_report LEFT JOIN stg_style_class ON style = style_code
-- 改版上下文（最近一次改版）按方案 A 暂不做，后续如需可在看板层直接 join style_revision

with r as (
    select * from "lake"."returns_demo_staging"."stg_return_report"
),

sc as (
    select * from "lake"."returns_demo_staging"."stg_style_class"
),

joined as (
    select
        r.src_id,
        r.src_table,
        r.return_date_str,
        r.return_date_dt,
        r.order_id,
        r.sku,
        r.asin,
        r.fnsku,
        r.product_name,
        r.quantity,
        r.fulfillment_center_id,
        r.detailed_disposition,
        r.reason,
        r.status,
        r.license_plate_number,
        r.customer_comments,
        r.deal_purchase_date,
        r.deal_return_date,
        r.shop_code,
        r.deleted,
        r.create_time,
        r.last_modified_time,
        r.style,
        r.color,
        r.size_code,
        r.three_class,
        sc.is_do_good
    from r
    left join sc on r.style = sc.style_code
)

select * from joined
  );
