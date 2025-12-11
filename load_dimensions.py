# load_dimensions.py
import pandas as pd
import duckdb
from datetime import date
from db import get_conn

DATA_DIR = "data"

def get_next_key(conn, table, key_column):
    q = f"SELECT COALESCE(MAX({key_column}), 0) + 1 FROM {table}"
    return conn.execute(q).fetchone()[0]

def load_dim_date(start_year=2022, end_year=2026):
    conn = get_conn()
    count = conn.execute("SELECT COUNT(*) FROM dw_dim_date").fetchone()[0]
    if count > 0:
        print("dim_date already loaded.")
        conn.close()
        return
    
    dates = pd.date_range(f"{start_year}-01-01", f"{end_year}-12-31")
    df = pd.DataFrame({
        "date_key": dates.strftime("%Y%m%d").astype(int),
        "full_date": dates,
        "day": dates.day,
        "month": dates.month,
        "year": dates.year,
        "quarter": dates.quarter,
        "day_of_week": dates.strftime("%A"),
        "is_weekend": dates.dayofweek.isin([5,6])
    })

    conn.register("tmp_df", df)
    conn.execute("INSERT INTO dw_dim_date SELECT * FROM tmp_df")
    conn.unregister("tmp_df")
    conn.close()
    print(f"Loaded {len(df)} rows into dw_dim_date.")

def load_dim_product():
    conn = get_conn()
    df = pd.read_csv(f"{DATA_DIR}/products.csv")

    for _, row in df.iterrows():
        # Check if product exists
        existing = conn.execute(
            "SELECT product_key FROM dw_dim_product WHERE product_id = ?",
            (row["product_id"],)
        ).fetchall()

        if existing:
            # Update existing product (Type 1)
            conn.execute("""
                UPDATE dw_dim_product 
                SET product_name=?, category=?, subcategory=?, unit_price=?, updated_at=CURRENT_TIMESTAMP
                WHERE product_id=?
            """, (row["product_name"], row["category"], row["subcategory"], float(row["unit_price"]), row["product_id"]))
        else:
            # Assign new key properly
            new_key = conn.execute("SELECT COALESCE(MAX(product_key), 0) + 1 FROM dw_dim_product").fetchone()[0]
            conn.execute("""
                INSERT INTO dw_dim_product (product_key, product_id, product_name, category, subcategory, unit_price)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (new_key, row["product_id"], row["product_name"], row["category"], row["subcategory"], float(row["unit_price"])))

    conn.commit()
    conn.close()
    print("dw_dim_product loaded with proper keys.")



def load_dim_customer_scd2():
    conn = get_conn()
    df = pd.read_csv(f"{DATA_DIR}/customers.csv")
    today = date.today().isoformat()

    for _, row in df.iterrows():
        existing = conn.execute("""
            SELECT customer_key, customer_name, email, country, city, segment
            FROM dw_dim_customer
            WHERE customer_id = ? AND is_current = TRUE
        """, (row["customer_id"],)).fetchall()

        if existing:
            cur = existing[0]
            changed = (
                cur[1] != row["customer_name"] or
                cur[2] != row["email"] or
                cur[3] != row["country"] or
                cur[4] != row["city"] or
                cur[5] != row["segment"]
            )

            if changed:
                # CLOSE OLD RECORD
                conn.execute("""
                    UPDATE dw_dim_customer 
                    SET valid_to=?, is_current=FALSE 
                    WHERE customer_key=?
                """, (today, cur[0]))

                # INSERT NEW VERSION
                new_key = get_next_key(conn, "dw_dim_customer", "customer_key")
                conn.execute("""
                    INSERT INTO dw_dim_customer
                    (customer_key, customer_id, customer_name, email, country, city, segment,
                     valid_from, is_current)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, TRUE)
                """, (new_key, row["customer_id"], row["customer_name"],
                      row["email"], row["country"], row["city"], row["segment"], today))
        else:
            # FIRST VERSION
            new_key = get_next_key(conn, "dw_dim_customer", "customer_key")
            conn.execute("""
                INSERT INTO dw_dim_customer
                (customer_key, customer_id, customer_name, email, country, city, segment,
                 valid_from, is_current)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, TRUE)
            """, (new_key, row["customer_id"], row["customer_name"],
                  row["email"], row["country"], row["city"], row["segment"], today))

    conn.commit()
    conn.close()
    print("dim_customer loaded (SCD Type 2).")

if __name__ == "__main__":
    load_dim_date()
    load_dim_product()
    load_dim_customer_scd2()
