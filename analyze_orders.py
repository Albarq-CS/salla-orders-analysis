from pathlib import Path

import pandas as pd

file_path = Path(__file__).with_name("all_orders_151_2026_11_23_to_29.xlsx")
orders = pd.read_excel(file_path, sheet_name="الطلبات")

active_orders = orders.loc[orders["حالة الطلب"] != "ملغي"]
order_values = active_orders["إجمالي الطلب"]

print(f"عدد الطلبات بعد استبعاد الملغي: {active_orders['رقم الطلب'].nunique()}")
print(f"مجموع قيم الطلبات: {order_values.sum():,.2f} ريال")
print(f"متوسط قيمة الطلب: {order_values.mean():,.2f} ريال")
daily_orders = active_orders.assign(
    order_day=pd.to_datetime(active_orders["تاريخ ووقت الإنشاء"]).dt.date
)

daily_summary = daily_orders.groupby("order_day").agg(
    order_count=("رقم الطلب", "nunique"),
    total_order_value=("إجمالي الطلب", "sum"),
    average_order_value=("إجمالي الطلب", "mean"),
)

print("\nملخص الطلبات حسب اليوم:")
print(daily_summary.round(2).to_string())
output_path = file_path.with_name("daily_orders_summary.csv")

daily_summary.to_csv(
    output_path,
    encoding="utf-8-sig",
    float_format="%.2f",
    index_label="order_day",
)

print(f"\nتم حفظ الملخص في: {output_path}")