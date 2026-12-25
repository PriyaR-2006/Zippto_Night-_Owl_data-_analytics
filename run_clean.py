from pathlib import Path
import duckdb

con = duckdb.connect("zippto.db")
con.execute(Path("sql/01_clean.sql").read_text())
print(con.sql("SELECT COUNT(*) FROM clean WHERE status='DELIVERED'"))