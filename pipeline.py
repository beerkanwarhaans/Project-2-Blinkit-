import sqlite3
import pandas as pd

clean = pd.read_csv("orders_clean.csv")
conn = sqlite3.connect(":memory:")
clean.to_sql("orders_clean", conn, index=False, if_exists="replace")

for path in ["sql/01_baseline.sql", "sql/02_dayparts.sql", "sql/03_clusters.sql"]:
    print("=" * 70)
    print("RUNNING:", path)
    with open(path, "r", encoding="utf-8") as f:
        sql_script = f.read()
    for stmt in [s.strip() for s in sql_script.split(";") if s.strip()]:
        df = pd.read_sql_query(stmt, conn)
        print(df.to_string(index=False))
        print()

conn.close()