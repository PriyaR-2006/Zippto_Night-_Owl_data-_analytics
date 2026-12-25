from pathlib import Path
import duckdb

con = duckdb.connect("zippto.db")
for stmt in duckdb.extract_statements(Path("sql/02_questions.sql").read_text()):
    result = con.sql(stmt.query)
    if result is not None:
        print(result)
