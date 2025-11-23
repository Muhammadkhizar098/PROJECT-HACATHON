"""Load cleaned CSV into a SQL database. By default uses SQLite for simplicity.
Optional: enable SQL Server by setting sql_server.enabled = true in config.yaml and providing a connection string.
"""
import os
import sqlite3
import pandas as pd
import yaml
import sqlalchemy
try:
    import pyodbc
except:
    pyodbc = None

CONFIG_PATH = 'config.yaml'

def load_config():
    with open(CONFIG_PATH) as f:
        return yaml.safe_load(f)

def load_into_sqlite(df, db_path):
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path)
    df.to_sql('products', conn, if_exists='replace', index=False)
    cur = conn.cursor()
    cur.execute('SELECT COUNT(*) FROM products')
    cnt = cur.fetchone()[0]
    conn.close()
    print(f'Inserted {cnt} rows into SQLite at {db_path}')

def load_into_sql_server(df, conn_str):
    if pyodbc is None:
        raise RuntimeError('pyodbc not installed or available')
    engine = sqlalchemy.create_engine("mssql+pyodbc:///?odbc_connect=%s" % conn_str)
    df.to_sql('products', engine, if_exists='replace', index=False)
    with engine.connect() as conn:
        res = conn.execute('SELECT COUNT(*) FROM products')
        cnt = res.scalar()
    print(f'Inserted {cnt} rows into SQL Server')

def main():
    cfg = load_config()
    cleaned = cfg.get('cleaned_csv','data/cleaned_products.csv')
    if not os.path.exists(cleaned):
        print(f'Cleaned file {cleaned} not found. Run cleaner first.')
        return
    df = pd.read_csv(cleaned)
    # SQLite load
    sqlite_db = cfg.get('sqlite_db','data/banggood.db')
    load_into_sqlite(df, sqlite_db)

    # Optional SQL Server
    sql_cfg = cfg.get('sql_server', {})
    if sql_cfg.get('enabled', False):
        conn_str = sql_cfg.get('connection_string')
        if not conn_str:
            print('SQL Server enabled but no connection string provided in config.yaml')
        else:
            load_into_sql_server(df, conn_str)

if __name__ == '__main__':
    main()
