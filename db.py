# db.py
import duckdb
import pandas as pd
from pathlib import Path

DB_FILE = 'warehouse.duckdb'

def get_conn():
    conn = duckdb.connect(database=DB_FILE, read_only=False)
    return conn

def to_df(query, params=None):
    conn = get_conn()
    if params:
        return conn.execute(query, params).df()
    else:
        return conn.execute(query).df()

def exec_sql(sql, params=None):
    conn = get_conn()
    if params:
        conn.execute(sql, params)
    else:
        conn.execute(sql)
    conn.commit()
    conn.close()

def write_table(df: pd.DataFrame, table_name: str, overwrite=False):
    conn = get_conn()
    if overwrite:
        conn.execute(f"DROP TABLE IF EXISTS {table_name}")
    conn.register('tmp_df', df)
    conn.execute(f"CREATE TABLE IF NOT EXISTS {table_name} AS SELECT * FROM tmp_df")
    conn.unregister('tmp_df')
    conn.close()
