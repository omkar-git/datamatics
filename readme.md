# Mini Data Warehouse Project

This project demonstrates a small-scale, fully functional **data warehouse** implemented in Python using DuckDB. It includes realistic data generation, ETL pipelines, Slowly Changing Dimensions (SCDs), a star schema, incremental loading, and basic analytics with reporting.  

---

## **Project Overview**

We built a miniature data warehouse that simulates a retail scenario:

- **Customers** with varying segments  
- **Products** across categories and subcategories  
- **Orders** spanning multiple dates, including incremental updates  

The warehouse supports:

- **ETL pipelines** for loading data  
- **SCD handling** for dimensional data (Type 1 & Type 2)  
- **Star schema modeling** for analytics  
- **Incremental loading** of new data  
- **Basic reporting and visualization**  

---

## **Key Components**

### 1. Data Generation

- Script: `generate_data.py`  
- Generates:  
  - `customers.csv` → 200 customers  
  - `products.csv` → 100 products  
  - `orders.json` → 2,000 orders  
  - `orders_incremental.json` → 50 new orders  
- Uses `Faker` for realistic names, emails, locations, and product colors.  

---

### 2. Schema Setup

- Script: `setup_schema.py`  
- Creates the following tables in DuckDB:  

**Dimension tables:**

- `dw_dim_date` → calendar dates with day, month, quarter, weekend flags  
- `dw_dim_product` → product metadata with Type 1 updates  
- `dw_dim_customer` → customer metadata with Type 2 SCD  

**Fact table:**

- `dw_fact_sales` → transactional order data  

**Staging tables:**

- `stg_orders`, `stg_customers`, `stg_products` → temporary staging for ETL  

**ETL control table:**

- `etl_control` → logs last load timestamp, status, records processed  

---

### 3. Dimension Loading (ETL)

- Script: `load_dimensions.py`  
- Handles:

  **Products (Type 1):** overwrite updates for product attributes  
  **Customers (Type 2):** track historical changes with `valid_from` / `valid_to`  

- Date dimension is pre-populated for 2022–2026.  

---

### 4. Fact Loading

- Script: `load_facts.py`  
- Loads orders from staging into `dw_fact_sales`  
- Ensures foreign keys (`product_key`, `customer_key`, `date_key`) reference dimensions  
- Supports **incremental loading** via `orders_incremental.json`  

---

### 5. Analytics & Reporting

- Script: `analytics.py` (or via Flask API `app.py`)  
- Provides:  
  - Total revenue, total orders, active customers, total products  
  - Top 10 products by revenue chart  
- Flask API serves charts dynamically in the browser without saving files:  
  - Endpoint: `/top-products`  

---

### 6. ETL Orchestration

- Script: `run_etl.py`  
- Runs the pipeline end-to-end:  
  1. Generate data  
  2. Setup schema  
  3. Load dimensions  
  4. Load facts  
  5. Run analytics  

---

## **How to Run**

1. **Clone the repo & create virtual environment:**

```bash
git clone <repo-url>
cd datamatics
python3 -m venv venv
source venv/bin/activate  # Mac/Linux
venv\Scripts\activate     # Windows
pip install -r requirements.txt
