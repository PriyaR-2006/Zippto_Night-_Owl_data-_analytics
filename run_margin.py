from pathlib import Path
import duckdb

con = duckdb.connect("zippto.db")
for stmt in duckdb.extract_statements(Path("sql/03_margin.sql").read_text()):
    result = con.sql(stmt.query)
    if result is not None:
        print(result)
