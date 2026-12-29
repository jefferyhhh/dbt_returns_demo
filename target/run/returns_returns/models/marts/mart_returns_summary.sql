
    

    create  table
      "lake"."returns_demo_marts"."mart_returns_summary__dbt_tmp"
  
    
    as (
      -- mart_returns_summary：退货聚合（无 refund_amount，用 quantity；region→shop_code）
-- 粒度：style × return_date_dt × shop_code × reason
-- 来源：int_return_joined（即 stg_return_report 明细 + is_do_good）
-- 看板可在此基础上向上 roll up（按款号/日期/店铺/原因任意聚合）

with src as (
    select * from "lake"."returns_demo_intermediate"."int_return_joined"
),

agg as (
    select
        style,
        return_date_dt,
        shop_code,
        reason,
        count(*)                            as return_cnt,
        coalesce(sum(quantity), 0)          as return_qty,
        count(distinct order_id)            as return_order_cnt,
        count(*) filter (where is_do_good = 'Y') as do_good_return_cnt,
        count(*) filter (where is_do_good = 'N') as normal_return_cnt
    from src
    group by 1, 2, 3, 4
)

select * from agg
    );
    
  