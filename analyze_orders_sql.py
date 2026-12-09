from pathlib import Path
import sqlite3

import pandas as pd

file_path = Path(__file__).with_name("all_orders_151_2026_11_23_to_29.xlsx")
orders = pd.read_excel(file_path, sheet_name="الطلبات")

database = sqlite3.connect(":memory:")
orders.to_sql("orders", database, index=False)

query = """
SELECT
    COUNT(DISTINCT "رقم الطلب") AS order_count,
    ROUND(SUM("إجمالي الطلب"), 2) AS total_order_value,
    ROUND(AVG("إجمالي الطلب"), 2) AS average_order_value
FROM orders
WHERE "حالة الطلب" <> 'ملغي'
"""

result = pd.read_sql_query(query, database)
print(result.to_string(index=False))
order_items = pd.read_excel(file_path, sheet_name="بنود الطلبات")
order_items.to_sql("order_items", database, index=False)

top_products_query = """
SELECT
    items."اسم المنتج" AS product_name,
    SUM(items."الكمية") AS units_ordered,
    COUNT(DISTINCT items."رقم الطلب") AS order_count
FROM order_items AS items
INNER JOIN orders AS orders_data
    ON items."رقم الطلب" = orders_data."رقم الطلب"
WHERE orders_data."حالة الطلب" <> 'ملغي'
GROUP BY items."اسم المنتج"
ORDER BY units_ordered DESC, product_name ASC
LIMIT 5
"""

top_products = pd.read_sql_query(top_products_query, database)
print("\nأعلى 5 منتجات حسب الكمية المطلوبة:")
print(top_products.to_string(index=False))
products_output = file_path.with_name("top_products.csv")
top_products.to_csv(products_output, index=False, encoding="utf-8-sig")
database.close()
