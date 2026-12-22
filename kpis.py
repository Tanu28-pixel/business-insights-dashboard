from pathlib import Path
import sqlite3
import pandas as pd

DATA_DIR = Path(__file__).resolve().parent / "data"
DB_PATH = DATA_DIR / "sales.db"

def load_database(df, db_path=DB_PATH):
    df = df.rename(columns={
        "Invoice": "invoice", "StockCode": "stock_code",
        "Description": "description", "Quantity": "quantity",
        "InvoiceDate": "invoice_date", "Price": "price",
        "Customer ID": "customer_id", "Country": "country",
        "Revenue": "revenue"})
    with sqlite3.connect(db_path) as conn:
        df.to_sql("sales", conn, if_exists="replace", index=False)

QUERIES = {
    "summary": """
        SELECT ROUND(SUM(revenue), 2) AS total_revenue,
               COUNT(DISTINCT invoice) AS orders,
               COUNT(DISTINCT customer_id) AS customers,
               ROUND(SUM(revenue) / COUNT(DISTINCT invoice), 2) AS avg_order_value
        FROM sales""",
    "monthly_trend": """
        WITH m AS (
            SELECT strftime('%Y-%m', invoice_date) AS month, SUM(revenue) AS revenue
            FROM sales GROUP BY month),
        last AS (SELECT MAX(invoice_date) AS d FROM sales)
        SELECT month, ROUND(revenue, 2) AS revenue,
               CASE WHEN month = strftime('%Y-%m', d)
                     AND date(d) < date(d, 'start of month', '+1 month', '-1 day')
                    THEN NULL
                    ELSE ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY month))
                               / LAG(revenue) OVER (ORDER BY month), 1)
               END AS growth_pct
        FROM m, last ORDER BY month""",
    "top_products": """
        SELECT MAX(description) AS product, ROUND(SUM(revenue), 2) AS revenue
        FROM sales GROUP BY stock_code ORDER BY revenue DESC LIMIT 10""",
    "top_countries": """
        SELECT country, ROUND(SUM(revenue), 2) AS revenue,
               ROUND(100.0 * SUM(revenue) / (SELECT SUM(revenue) FROM sales), 1) AS share_pct
        FROM sales GROUP BY country ORDER BY revenue DESC LIMIT 10""",
    "repeat_rate": """
        WITH c AS (
            SELECT customer_id, COUNT(DISTINCT invoice) AS orders
            FROM sales WHERE customer_id IS NOT NULL GROUP BY customer_id)
        SELECT ROUND(100.0 * SUM(orders > 1) / COUNT(*), 1) AS repeat_rate_pct FROM c""",
}

def get_kpis(db_path=DB_PATH):
    with sqlite3.connect(db_path) as conn:
        return {name: pd.read_sql(q, conn) for name, q in QUERIES.items()}

if __name__ == "__main__":
    load_database(pd.read_csv(DATA_DIR / "sales_clean.csv", low_memory=False))
    for name, table in get_kpis().items():
        print(f"\n--- {name} ---")
        print(table.to_string(index=False))