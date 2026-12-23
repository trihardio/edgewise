import duckdb
from pathlib import Path
D = Path(__file__).parent / "data"; c = duckdb.connect(); c.execute("set memory_limit='1200MB'; set threads=3; set preserve_insertion_order=false"); F = f"'{D}/facts/Facts_UsGaap.parquet'"
print([(r[0], r[1]) for r in c.execute(f"describe select * from {F}").fetchall()])
print(c.execute(f"select count(*), count(distinct source_folder), min(filed), max(filed) from {F}").fetchone())
print(c.execute(f"select filed[:4] y, count(*) n, count(distinct source_folder) firms from {F} group by 1 order by 1").fetchall())
print(c.execute(f"select * from {F} limit 1").df().T.to_string()[:1200])
