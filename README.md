# dbt_returns

退货分析的 dbt-duckdb 数据转换工程。

## 结构

```
dbt_returns/
├── dbt_project.yml
├── profiles.yml             # DuckDB 路径由 DUCKDB_PATH 决定
├── models/
│   ├── staging/             # view：stg_return_report / stg_day_sales / stg_sku_dim / stg_style_class / stg_style_revision / stg_retag_results
│   ├── intermediate/        # view：int_return_joined / int_return_tagged
│   └── marts/               # table：mart_returns_summary / mart_return_rate / mart_retag_summary
└── seeds/
    ├── tag_dict.csv         # 服装向子原因枚举（tag_type / tag_value）。部位×方向规则在 retag/rules/fit_body.yaml
    └── style_revision.csv   # 人工维护的款式改版记录
```

`stg_retag_results` 读 DuckDB `retag.results`（由 `python -m retag.run_retag` 回写）。打标后需重跑：

```sh
uv run --env-file .env dbt run --select mart_retag_summary --profiles-dir dbt_returns --project-dir dbt_returns
```

## 运行

```sh
pip install dbt-duckdb
# 先 python scripts/ingest.py（增量取数 → raw，再 dbt seed + dbt run）

uv run dbt seed --profiles-dir dbt_returns --project-dir dbt_returns
uv run dbt run --profiles-dir dbt_returns --project-dir dbt_returns
uv run dbt test --profiles-dir dbt_returns --project-dir dbt_returns
```

Windows 遇 `UnicodeDecodeError: 'gbk'` 时先设 `$env:PYTHONUTF8="1"`。

## 模型

- `int_return_joined`：退货明细 + `is_do_good`。改版不在此做 ASOF
- `int_return_tagged`：明细 INNER JOIN 打标长表，保留 `deal_purchase_date`（改版段按订单日归属）
- `mart_returns_summary`：`style × return_date_dt × shop_code × reason`
- `mart_return_rate`：`style_code × purchases_date`。`sales_qty` 来自日销 `purchases_quantity`；`ret_qty` 来自 `int_return_joined.quantity`（`deal_purchase_date`）。不用日销 `return_quantity`
- `mart_retag_summary`：`style × deal_purchase_date × reason × tag_type × tag_value`；另含 `tag_type='body_part_x_fit_direction'`、`tag_value='部位|方向'`

## 统计口径（看板消费）

- 退货率按 `purchases_date`；近 60 天订单不纳入
- 退货率改版段起点 = 改版日 + 60 天，最后一段终点 = `today - 60`；空段跳过。初版 = 最早订单日到首次改版日 + 60 天
- 退货笔数、月度退货量、原因排行与改版分段都按 `deal_purchase_date` 归属。全期笔数含近 60 天订单。退货率改版段截止到 `today - 60`；退货原因分析分段不截这 60 天

款号字段：`stg_return_report.style` 与 `stg_day_sales.style_code`。
