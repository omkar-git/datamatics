import duckdb
import pandas as pd
import matplotlib.pyplot as plt
from db import get_conn

def run_query(sql):
    conn = get_conn()
    df = conn.execute(sql).df()
    conn.close()
    return df

def summary():
    conn = get_conn()
    total_rev = conn.execute("SELECT SUM(total_amount) FROM dw_fact_sales").fetchone()[0] or 0
    total_orders = conn.execute("SELECT COUNT(DISTINCT order_id) FROM dw_fact_sales").fetchone()[0] or 0
    active_customers = conn.execute("SELECT COUNT(*) FROM dw_dim_customer WHERE is_current=TRUE").fetchone()[0] or 0
    total_products = conn.execute("SELECT COUNT(*) FROM dw_dim_product").fetchone()[0] or 0
    print(f"Total revenue: ${total_rev:,.2f}")
    print(f"Total orders: {total_orders}")
    print(f"Active customers: {active_customers}")
    print(f"Total products: {total_products}")
    conn.close()

def top_products_chart():
    sql = """
    SELECT p.product_name, SUM(f.total_amount) as revenue
    FROM dw_fact_sales f
    JOIN dw_dim_product p ON f.product_key = p.product_key
    GROUP BY p.product_name
    ORDER BY revenue DESC
    LIMIT 10
    """
    df = run_query(sql)
    plt.figure(figsize=(10,6))
    plt.barh(df['product_name'][::-1], df['revenue'][::-1])
    plt.title('Top 10 Products by Revenue')
    plt.xlabel('Revenue')
    plt.tight_layout()
    plt.savefig('reports/top_products.png')
    print("Saved reports/top_products.png")

if __name__ == '__main__':
    import os
    os.makedirs('reports', exist_ok=True)
    summary()
    top_products_chart()
