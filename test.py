from db import get_conn

conn = get_conn()
print(conn.execute("SELECT COUNT(*) FROM dw_fact_sales").fetchone())
print(conn.execute("SELECT product_key FROM dw_fact_sales LIMIT 5").fetchall())
conn.close()
