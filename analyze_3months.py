
from pathlib import Path
import sqlite3

import pandas as pd

file_path = Path(__file__).with_name("3months.xlsx")
orders = pd.read_excel(file_path, dtype={"رقم الطلب": str})

orders["تاريخ الطلب"] = pd.to_datetime(
    orders["تاريخ الطلب"], format="%Y-%m-%d %H:%M"
)
orders["الشهر"] = orders["تاريخ الطلب"].dt.to_period("M")

monthly_counts = orders.groupby("الشهر")["رقم الطلب"].nunique()
monthly_status = pd.crosstab(orders["الشهر"], orders["حالة الطلب"])

print("عدد الطلبات الفريدة لكل شهر:")
print(monthly_counts.to_string())
print(f"\nإجمالي الطلبات الفريدة: {orders['رقم الطلب'].nunique():,}")

print("\nتوزيع الطلبات حسب الشهر والحالة:")
print(monthly_status.to_string())
delivered = orders.loc[orders["حالة الطلب"] == "تم التوصيل"].copy()
delivered["صافي المبيعات"] = pd.to_numeric(delivered["صافي المبيعات"])

monthly_sales = delivered.groupby("الشهر").agg(
    delivered_order_count=("رقم الطلب", "nunique"),
    delivered_net_sales=("صافي المبيعات", "sum"),
)

monthly_sales["average_net_value"] = (
    monthly_sales["delivered_net_sales"]
    / monthly_sales["delivered_order_count"]
)

print("\nصافي مبيعات الطلبات الموصّلة حسب شهر إنشاء الطلب:")
print(monthly_sales.round(2).to_string())
monthly_summary = monthly_counts.rename("total_order_count").to_frame()
monthly_summary = monthly_summary.join(monthly_sales)

output_path = file_path.with_name("monthly_orders_summary.csv")
monthly_summary.to_csv(
    output_path,
    index_label="order_month",
    encoding="utf-8-sig",
    float_format="%.2f",
)

print(f"\nتم حفظ الملخص الشهري في: {output_path}")
product_pattern = (
    r"(?s)'\(SKU:\s*(?P<sku>[^)]+)\)"
    r"(?P<product_name>.*?)\(Qty:\s*(?P<quantity>[0-9]+)\s*\)'"
)

order_items = (
    orders["اسماء المنتجات مع SKU"]
    .str.extractall(product_pattern)
    .droplevel("match")
    .join(orders["رقم الطلب"])
    .rename(columns={"رقم الطلب": "order_id"})
    .reset_index(drop=True)
)

order_items["sku"] = order_items["sku"].str.strip()
order_items["product_name"] = order_items["product_name"].str.strip()
order_items["quantity"] = order_items["quantity"].astype(int)

print(f"\nعدد بنود المنتجات: {len(order_items):,}")
print(f"عدد الطلبات المرتبطة بالبنود: {order_items['order_id'].nunique():,}")
print(f"إجمالي الوحدات بجميع الحالات: {order_items['quantity'].sum():,}")
product_pattern = (
    r"(?s)'\(SKU:\s*(?P<sku>[^)]+)\)"
    r"(?P<product_name>.*?)\(Qty:\s*(?P<quantity>[0-9]+)\s*\)'"
)

order_items = (
    orders["اسماء المنتجات مع SKU"]
    .str.extractall(product_pattern)
    .droplevel("match")
    .join(orders["رقم الطلب"])
    .rename(columns={"رقم الطلب": "order_id"})
    .reset_index(drop=True)
)

order_items["sku"] = order_items["sku"].str.strip()
order_items["product_name"] = order_items["product_name"].str.strip()
order_items["quantity"] = order_items["quantity"].astype(int)

print(f"\nعدد بنود المنتجات: {len(order_items):,}")
print(f"عدد الطلبات المرتبطة بالبنود: {order_items['order_id'].nunique():,}")
print(f"إجمالي الوحدات بجميع الحالات: {order_items['quantity'].sum():,}")

database = sqlite3.connect(":memory:")
orders[["رقم الطلب", "حالة الطلب"]].to_sql("orders", database, index=False)
order_items.to_sql("order_items", database, index=False)

top_products_query = """
SELECT
    items.sku,
    MIN(items.product_name) AS product_name,
    SUM(items.quantity) AS units_delivered,
    COUNT(DISTINCT items.order_id) AS delivered_order_count
FROM order_items AS items
JOIN orders
    ON items.order_id = orders."رقم الطلب"
WHERE orders."حالة الطلب" = 'تم التوصيل'
GROUP BY items.sku
ORDER BY units_delivered DESC, items.sku ASC
LIMIT 5
"""

top_products = pd.read_sql_query(top_products_query, database)
database.close()

print("\nأعلى 5 منتجات بالكميات في الطلبات الموصّلة:")
print(top_products.to_string(index=False))

products_path = file_path.with_name("top_products_3months.csv")
top_products.to_csv(products_path, index=False, encoding="utf-8-sig")