"""Build a local SQLite database (regional_sales.db) from the CSVs in Data_CSV/."""
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).parent
DB_PATH = ROOT / "regional_sales.db"

# CSV file -> table name (Sales_Orders_old.csv is an outdated copy, so it is skipped)
TABLES = {
    "2017_Budgets.csv": "2017_budgets",
    "Customers.csv": "customers",
    "Products.csv": "products",
    "Regions.csv": "regions",
    "State_Regions.csv": "state_regions",
    "sales_order.csv": "sales_order",
}

with sqlite3.connect(DB_PATH) as conn:
    for csv_name, table in TABLES.items():
        df = pd.read_csv(ROOT / "Data_CSV" / csv_name)
        df.to_sql(table, conn, if_exists="replace", index=False)
        print(f"{table}: {len(df)} rows")
print(f"Created {DB_PATH}")
