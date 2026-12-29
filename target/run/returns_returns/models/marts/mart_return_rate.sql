
    

    create  table
      "lake"."returns_demo_marts"."mart_return_rate__dbt_tmp"
  
    
    as (
      -- mart_return_rate：退货率（订单口径）
-- 粒度：style_code × purchases_date
-- 分母 sales_qty：stg_day_sales.purchases_quantity（销售只在日销表）
-- 分子 ret_qty：int_return_joined.quantity，按 deal_purchase_date 归到订单日
-- 日销表 return_quantity 历史段大量为 null，退货量 / 退货率分子一律不用它

with sales as (
    select
        style_code,
        purchases_date,
        sum(purchases_quantity) as sales_qty,
        count(distinct sku)     as sku_cnt
    from "lake"."returns_demo_staging"."stg_day_sales"
    where coalesce(deleted, false) = false
      and style_code is not null
    group by 1, 2
),

returns as (
    select
        style as style_code,
        deal_purchase_date as purchases_date,
        coalesce(sum(quantity), 0) as ret_qty
    from "lake"."returns_demo_intermediate"."int_return_joined"
    where style is not null
      and deal_purchase_date is not null
    group by 1, 2
),

keys as (
    select style_code, purchases_date from sales
    union
    select style_code, purchases_date from returns
),

joined as (
    select
        k.style_code,
        k.purchases_date,
        coalesce(s.sales_qty, 0) as sales_qty,
        coalesce(r.ret_qty, 0)   as ret_qty,
        coalesce(s.sku_cnt, 0)   as sku_cnt
    from keys k
    left join sales s
        on k.style_code = s.style_code
       and k.purchases_date = s.purchases_date
    left join returns r
        on k.style_code = r.style_code
       and k.purchases_date = r.purchases_date
)

select
    *,
    case
        when coalesce(sales_qty, 0) = 0 then null
        else cast(ret_qty as double) / cast(sales_qty as double)
    end as return_rate
from joined
    );
    
  