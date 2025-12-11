# load_facts.py
import pandas as pd
import json
from db import get_conn
from datetime import datetime

DATA_DIR = "data"

def get_next_key(conn, table, key_column):
    q = f"SELECT COALESCE(MAX({key_column}), 0) + 1 FROM {table}"
    return conn.execute(q).fetchone()[0]

def load_staging_orders(is_incremental=False):
    conn = get_conn()
    file = f"{DATA_DIR}/orders_incremental.json" if is_incremental else f"{DATA_DIR}/orders.json"

    with open(file, "r") as f:
        orders = json.load(f)

    df = pd.DataFrame(orders)

    # Load all (simple version)
    conn.execute("DELETE FROM stg_orders")
    conn.register("tmp", df)
    conn.execute("INSERT INTO stg_orders SELECT * FROM tmp")
    conn.unregister("tmp")
    conn.close()

    print(f"Loaded {len(df)} rows into stg_orders.")
    return len(df)

def load_fact_sales():
    conn = get_conn()

    df = conn.execute("""
        SELECT s.* 
        FROM stg_orders s
        LEFT JOIN dw_fact_sales f ON s.order_id = f.order_id
        WHERE f.order_id IS NULL
    """).df()

    if df.empty:
        print("No new fact rows.")
        return 0

    loaded = 0

    for _, row in df.iterrows():
        date_key = int(pd.to_datetime(row["order_date"]).strftime("%Y%m%d"))

        cust = conn.execute("""
            SELECT customer_key 
            FROM dw_dim_customer 
            WHERE customer_id = ? AND is_current = TRUE
        """, (row["customer_id"],)).fetchone()

        prod = conn.execute("""
            SELECT product_key
            FROM dw_dim_product
            WHERE product_id = ?
        """, (row["product_id"],)).fetchone()

        if not cust or not prod:
            continue

        new_key = get_next_key(conn, "dw_fact_sales", "sales_key")

        conn.execute("""
            INSERT INTO dw_fact_sales
            (sales_key, date_key, customer_key, product_key, order_id,
             quantity, unit_price, discount, total_amount)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (new_key, date_key, cust[0], prod[0], row["order_id"],
              int(row["quantity"]), float(row["unit_price"]),
              float(row["discount"]), float(row["total_amount"])))

        loaded += 1

    conn.commit()
    conn.close()
    print(f"Loaded {loaded} new fact_sales rows.")
    return loaded

if __name__ == "__main__":
    load_staging_orders(is_incremental=False)
    load_fact_sales()
