import duckdb
from pathlib import Path

this_dir = Path(__file__).parent
root_dir = this_dir.parent.parent
data_dir = root_dir / 'data'
definitions_dir = root_dir / 'definitions'

# 1. Query raw person metrics from DuckDB
conn = duckdb.connect(data_dir / "metrics.duckdb")
tables = [row[0] for row in conn.execute("SHOW TABLES;").fetchall()]
print(f"Found {len(tables)} tables: {tables}\n")

# 2. Inspect each table's schema and row count
for table in tables:
    print(f"=== Table: {table} ===")
    
    # Get row count
    count = conn.execute(f"SELECT COUNT(*) FROM {table};").fetchone()[0]
    print(f"Total Rows: {count}")
    
    # Get column definitions
    print("Schema:")
    schema_df = conn.execute(f"DESCRIBE {table};").df()
    print(schema_df[["column_name", "column_type"]])
    
    # Preview sample data (first 3 rows)
    if count > 0:
        print("\nSample Data:")
        print(conn.execute(f"SELECT * FROM {table} LIMIT 3;").df())
    
    print("\n" + "-" * 40 + "\n")

conn.close()