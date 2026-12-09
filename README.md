# salla-orders-analysis
Salla e-commerce order analytics using Excel, Python, SQLite, and Power BI.
# Salla E-commerce Order Analytics

A three-month analysis of orders from a dates retailer on Salla. The project examines monthly order volume, delivered-order net sales, and product demand by SKU.

## Dashboard Preview

### Monthly Analysis
![Power BI dashboard showing monthly sales and order trends](dashboard-monthly.png)

### Weekly Analysis
![Power BI dashboard showing daily order values and top products](dashboard-week.png)


## Workflow

1. Validated weekly counts and order values with Excel PivotTables.
2. Used Python and pandas to standardize dates and amounts, check unique order counts, and separate the products listed in each order into individual line items. SKUs were kept as text to preserve leading zeros.
3. Joined line items to orders in SQLite by order ID and ranked SKUs by units in delivered orders.
4. Built a two-page Power BI report with weekly and monthly views, KPI cards, order-volume comparisons, and a top-five products chart.

## How the metrics work

| Metric | Definition |
| --- | --- |
| All orders | Distinct order IDs across all exported statuses. |
| Delivered orders | Orders marked as delivered when the data were exported, grouped by creation month. |
| Delivered-order net sales | Sum of the exported net sales field for delivered orders. |
| Average delivered-order net value | Delivered-order net sales divided by delivered order count for the selected period. |
| Top products | SKUs ranked by units in delivered orders. A separate count shows how many distinct orders contained each SKU. |

The export provides order creation dates and a snapshot of order statuses. The weekly view uses order totals. The monthly view uses the net sales field.

## Findings

- The day with the most orders differed from the day with the highest total order value.
- Delivered-order net sales declined from October to November as both delivered order count and average net order value fell.
- The highest-ranked SKU by units appeared in fewer orders than another SKU in the top five.

## Run the analysis

Use Python 3.11 with pandas and openpyxl. SQLite is included with Python.

```powershell
python -m pip install pandas openpyxl
python analyze_3months.py
```

Place an export with the matching schema next to the script as `3months.xlsx`. The script generates `monthly_orders_summary.csv` and `top_products_3months.csv` for Power BI.

Use synthetic example data and visuals for the public portfolio version. Keep the original commercial data, report, and exports private unless sharing is authorized.
