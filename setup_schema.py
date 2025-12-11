# setup_schema.py
import duckdb

SQL = """
-- DuckDB-compatible schema (no PK/FK/IDENTITY constraints)

CREATE TABLE IF NOT EXISTS dw_dim_date (
    date_key INTEGER,
    full_date DATE,
    day INTEGER,
    month INTEGER,
    year INTEGER,
    quarter INTEGER,
    day_of_week VARCHAR,
    is_weekend BOOLEAN
);

CREATE TABLE IF NOT EXISTS dw_dim_product (
    product_key INTEGER,
    product_id VARCHAR,
    product_name VARCHAR,
    category VARCHAR,
    subcategory VARCHAR,
    unit_price DOUBLE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS dw_dim_customer (
    customer_key INTEGER,
    customer_id VARCHAR,
    customer_name VARCHAR,
    email VARCHAR,
    country VARCHAR,
    city VARCHAR,
    segment VARCHAR,
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS dw_fact_sales (
    sales_key INTEGER,
    date_key INTEGER,
    customer_key INTEGER,
    product_key INTEGER,
    order_id VARCHAR,
    quantity INTEGER,
    unit_price DOUBLE,
    discount DOUBLE,
    total_amount DOUBLE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS stg_orders (
    order_id VARCHAR,
    customer_id VARCHAR,
    product_id VARCHAR,
    order_date DATE,
    quantity INTEGER,
    unit_price DOUBLE,
    discount DOUBLE,
    total_amount DOUBLE,
    loaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS stg_customers (
    customer_id VARCHAR,
    customer_name VARCHAR,
    email VARCHAR,
    country VARCHAR,
    city VARCHAR,
    segment VARCHAR,
    loaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS stg_products (
    product_id VARCHAR,
    product_name VARCHAR,
    category VARCHAR,
    subcategory VARCHAR,
    unit_price DOUBLE,
    loaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS etl_control (
    table_name VARCHAR,
    last_load_id VARCHAR,
    last_load_timestamp TIMESTAMP,
    records_processed INTEGER,
    status VARCHAR,
    error_message VARCHAR
);
"""

def run():
    conn = duckdb.connect("warehouse.duckdb")
    conn.execute(SQL)
    conn.close()
    print("DuckDB schema created successfully!")

if __name__ == "__main__":
    run()
