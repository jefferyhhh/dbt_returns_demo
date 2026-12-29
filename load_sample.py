#!/usr/bin/env python3
"""Load a small realistic sample into lake.raw_returns_demo. Does not touch other schemas."""
from datetime import date, datetime, timedelta
from pathlib import Path
import adbc_driver_flightsql.dbapi as flight
from adbc_driver_flightsql import DatabaseOptions

ROOT = Path("/home/limnos")

def admin_token():
    for line in (ROOT / "deploy/compose/.env").read_text().splitlines():
        line = line.strip()
        if line.startswith("GATEWAY_ADMIN_TOKEN="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise SystemExit("GATEWAY_ADMIN_TOKEN missing")

def connect():
    ca = (ROOT / "deploy/compose/ca.pem").read_text()
    return flight.connect(
        "grpc+tls://localhost:8443",
        db_kwargs={
            DatabaseOptions.AUTHORIZATION_HEADER.value: f"Bearer {admin_token()}",
            DatabaseOptions.TLS_ROOT_CERTS.value: ca,
        },
    )

def lit(v):
    if v is None:
        return "NULL"
    if isinstance(v, bool):
        return "TRUE" if v else "FALSE"
    if isinstance(v, (int, float)):
        return str(v)
    if isinstance(v, datetime):
        return "TIMESTAMP '" + v.strftime("%Y-%m-%d %H:%M:%S") + "'"
    if isinstance(v, date):
        return "DATE '" + v.isoformat() + "'"
    s = str(v).replace("'", "''")
    return "'" + s + "'"

styles = [
    # style, three_class, is_do_good, sizes, colors
    ("StraMLSFZ5913", "卫衣", "Y", ["S", "M", "L"], ["BLK", "GRY"]),
    ("HighWaistBoot31in888", "喇叭裤", "N", ["S", "M", "L", "XL"], ["BLK", "NVY"]),
    ("StraSportsBra8532", "运动内衣", "Y", ["S", "M", "L"], ["BLK", "PNK"]),
    ("ModalWideP29in9317", "阔腿裤", "N", ["S", "M", "L"], ["BEI", "BLK"]),
    ("Skorts4415", "裙裤", "Y", ["S", "M", "L"], ["BLK", "WHT"]),
    ("CasualDress4915", "连衣裙", "N", ["S", "M", "L"], ["BLU", "RED"]),
]
shops = ["AMZ-US", "AMZ-CA", "AMZ-UK"]
reasons = [
    "APPAREL_TOO_SMALL",
    "APPAREL_TOO_LARGE",
    "NOT_AS_DESCRIBED",
    "QUALITY_UNACCEPTABLE",
    "UNWANTED_ITEM",
    "DEFECTIVE",
]
comments = [
    "尺码偏小，穿着紧",
    "腰围偏大",
    "颜色和图片不一致",
    "面料起球",
    "不想要了",
    "缝线开了",
    "",
]

sku_rows = []
for style, klass, dog, sizes, colors in styles:
    for size in sizes:
        for color in colors:
            sku = f"{style}-{color}-{size}"
            sku_rows.append({
                "sku": sku,
                "style_code": style,
                "size_code": size,
                "color_code": color,
                "fabric_color": color,
                "fabric_type": "针织" if "Bra" in style or "Dress" in style else "梭织",
                "is_suit": "N",
                "three_class": klass,
                "root_sku": f"{style}-{color}",
            })

# one style present in returns but missing from style_class, to show the left join
orphan_style = "YogaS6in2414"
orphan_sku = f"{orphan_style}-BLK-M"
sku_rows.append({
    "sku": orphan_sku, "style_code": orphan_style, "size_code": "M", "color_code": "BLK",
    "fabric_color": "BLK", "fabric_type": "针织", "is_suit": "N", "three_class": "短裤",
    "root_sku": f"{orphan_style}-BLK",
})

style_class = [(s[0], s[2]) for s in styles]

start = date(2026, 10, 1)
sales = []
sid = 1
# 6 styles x 3 shops x several dates, plus sku variants
for di in range(12):
    d = start + timedelta(days=di * 3)
    for si, (style, klass, dog, sizes, colors) in enumerate(styles):
        for shop_i, shop in enumerate(shops):
            if (di + si + shop_i) % 3 == 2:
                continue
            size = sizes[(di + shop_i) % len(sizes)]
            color = colors[(si + di) % len(colors)]
            sku = f"{style}-{color}-{size}"
            qty = 2 + ((di + si + shop_i) % 8)
            sales.append((
                sid, "biz_day_sales_count", sku, f"{style}-{color}", sku,
                d, f"P{sid:05d}", qty, None if di % 4 == 0 else (di % 3),
                style, size, color, color, "针织", "N", klass, shop, False,
                datetime(2026, 12, 1, 8, 0, 0), datetime(2026, 12, 2, 1, 0, 0),
            ))
            sid += 1

# a deleted sales row that mart_return_rate should ignore
sales.append((
    sid, "biz_day_sales_count", "StraMLSFZ5913-BLK-M", "StraMLSFZ5913-BLK", "StraMLSFZ5913-BLK-M",
    date(2026, 10, 1), "PDEL", 99, 0, "StraMLSFZ5913", "M", "BLK", "BLK", "针织", "N", "卫衣", "AMZ-US", True,
    datetime(2026, 12, 1, 8, 0, 0), datetime(2026, 12, 2, 1, 0, 0),
))
sid += 1

returns = []
rid = 1
# returns tied to purchase dates that exist in sales, plus one orphan style
plan = [
    (0, 0, 0, 1, 0, False),
    (1, 1, 1, 2, 1, False),
    (2, 2, 0, 1, 2, False),
    (3, 0, 2, 1, 3, False),
    (4, 1, 0, 3, 4, False),
    (5, 2, 1, 1, 5, False),
    (6, 0, 1, 2, 0, False),
    (7, 1, 2, 1, 1, False),
    (8, 2, 0, 1, 2, False),
    (9, 0, 2, 2, 3, False),
    (2, 1, 1, 1, 4, False),
    (4, 2, 2, 1, 5, False),
    (5, 0, 0, 1, 1, False),
    (6, 1, 0, 4, 2, False),
    (1, 2, 2, 1, 0, True),   # deleted return, still flows into staging (models do not filter deleted on returns)
    (3, 1, 1, 1, 3, False),
    (7, 0, 1, 2, 4, False),
    (8, 1, 0, 1, 5, False),
    (0, 2, 1, 1, 2, False),
    (9, 2, 2, 1, 1, False),
    (4, 0, 1, 1, 0, False),
    (6, 2, 0, 2, 3, False),
]
for di, si, shop_i, qty, reason_i, deleted in plan:
    style, klass, dog, sizes, colors = styles[si]
    size = sizes[di % len(sizes)]
    color = colors[si % len(colors)]
    sku = f"{style}-{color}-{size}"
    purchase = start + timedelta(days=di * 3)
    ret = purchase + timedelta(days=8 + (di % 5))
    shop = shops[shop_i]
    returns.append((
        rid, "biz_amz_logistics_return_report", ret.isoformat(),
        f"111-{1000000+rid}-{2000000+rid}", sku, f"B0DEMO{rid:04d}", f"X00{rid:04d}",
        f"{style} {color} {size}", qty, "PHX7", "SELLABLE" if reason_i % 2 == 0 else "CUSTOMER_DAMAGED",
        reasons[reason_i], "Unit returned to inventory", f"LPN{rid:06d}", comments[reason_i],
        purchase, ret, shop, deleted,
        datetime.combine(ret, datetime.min.time()), datetime.combine(ret, datetime.min.time()),
        style, color, size, klass, datetime(2026, 12, 2, 1, 0, 0),
    ))
    rid += 1

# orphan style return: no style_class match
purchase = date(2026, 10, 16)
ret = date(2026, 10, 28)
returns.append((
    rid, "biz_amz_logistics_return_report", ret.isoformat(),
    f"111-{1000000+rid}-{2000000+rid}", orphan_sku, f"B0DEMO{rid:04d}", f"X00{rid:04d}",
    f"{orphan_style} BLK M", 1, "ONT8", "SELLABLE", "APPAREL_TOO_SMALL",
    "Unit returned to inventory", f"LPN{rid:06d}", "尺码偏小",
    purchase, ret, "AMZ-US", False,
    datetime(2026, 10, 28), datetime(2026, 10, 28),
    orphan_style, "BLK", "M", "短裤", datetime(2026, 12, 2, 1, 0, 0),
))
rid += 1

# return whose purchase date has no sales row, so mart_return_rate keeps a sales_qty=0 / null rate row
returns.append((
    rid, "biz_amz_logistics_return_report", "2026-11-20",
    f"111-{1000000+rid}-{2000000+rid}", "Skorts4415-BLK-S", "B0DEMO9999", "X009999",
    "Skorts4415 BLK S", 1, "LAX9", "SELLABLE", "UNWANTED_ITEM",
    "Unit returned to inventory", "LPN999999", "不想要了",
    date(2026, 11, 11), date(2026, 11, 20), "AMZ-DE", False,
    datetime(2026, 11, 20), datetime(2026, 11, 20),
    "Skorts4415", "BLK", "S", "裙裤", datetime(2026, 12, 2, 1, 0, 0),
))

ddl = {
"return_report": """
CREATE TABLE lake.raw_returns_demo.return_report (
  src_id BIGINT, src_table VARCHAR, return_date VARCHAR, order_id VARCHAR, sku VARCHAR,
  asin VARCHAR, fnsku VARCHAR, product_name VARCHAR, quantity INTEGER,
  fulfillment_center_id VARCHAR, detailed_disposition VARCHAR, reason VARCHAR, status VARCHAR,
  license_plate_number VARCHAR, customer_comments VARCHAR,
  deal_purchase_date DATE, deal_return_date DATE, shop_code VARCHAR, deleted BOOLEAN,
  create_time TIMESTAMP, last_modified_time TIMESTAMP,
  style VARCHAR, color VARCHAR, size VARCHAR, three_class VARCHAR, etl_loaded_at TIMESTAMP
)""",
"day_sales_count": """
CREATE TABLE lake.raw_returns_demo.day_sales_count (
  src_id BIGINT, src_table VARCHAR, sku VARCHAR, root_sku VARCHAR, new_sku_code VARCHAR,
  purchases_date DATE, purchases_number VARCHAR, purchases_quantity INTEGER, return_quantity INTEGER,
  style_code VARCHAR, size_code VARCHAR, color_code VARCHAR, fabric_color VARCHAR, fabric_type VARCHAR,
  is_suit VARCHAR, three_class VARCHAR, shop_code VARCHAR, deleted BOOLEAN,
  last_modified_time TIMESTAMP, etl_loaded_at TIMESTAMP
)""",
"sku_dim": """
CREATE TABLE lake.raw_returns_demo.sku_dim (
  sku VARCHAR, style_code VARCHAR, size_code VARCHAR, color_code VARCHAR, fabric_color VARCHAR,
  fabric_type VARCHAR, is_suit VARCHAR, three_class VARCHAR, root_sku VARCHAR
)""",
"style_class": """
CREATE TABLE lake.raw_returns_demo.style_class (
  style_code VARCHAR, is_do_good VARCHAR
)""",
}

def insert(cur, table, rows):
    if not rows:
        return
    values = ",\n".join("(" + ", ".join(lit(v) for v in row) + ")" for row in rows)
    cur.execute(f"INSERT INTO lake.raw_returns_demo.{table} VALUES {values}")

def main():
    conn = connect()
    cur = conn.cursor()
    cur.execute("CREATE SCHEMA IF NOT EXISTS lake.raw_returns_demo")
    for t in ddl:
        cur.execute(f"DROP TABLE IF EXISTS lake.raw_returns_demo.{t}")
        cur.execute(ddl[t])
    insert(cur, "return_report", returns)
    insert(cur, "day_sales_count", sales)
    insert(cur, "sku_dim", [tuple(r[k] for k in ["sku","style_code","size_code","color_code","fabric_color","fabric_type","is_suit","three_class","root_sku"]) for r in sku_rows])
    insert(cur, "style_class", style_class)
    for t in ddl:
        cur.execute(f"SELECT count(*) FROM lake.raw_returns_demo.{t}")
        print(t, cur.fetchone()[0])
    cur.close()
    conn.close()

if __name__ == "__main__":
    main()
