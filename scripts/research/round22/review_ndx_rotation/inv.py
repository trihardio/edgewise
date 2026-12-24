"""Inventory of the raw price tables this review can use."""
from pathlib import Path
import duckdb
D = Path(__file__).resolve().parent; O = D.parents[1] / "round19/us_factory/data"
c = duckdb.connect(); c.execute("set memory_limit='900MB'")
for p in ["yh.parquet", "tk.parquet", "defeatbeta/data/US/stock_prices.parquet", "defeatbeta/data/US/stock_dividend_events.parquet", "defeatbeta/data/US/stock_split_events.parquet"]:
    f = O / p
    if not f.exists(): print("missing", p); continue
    d = c.execute(f"describe select * from '{f}'").df(); print(p, f.stat().st_size // 10**6, "MB", list(zip(d.column_name, d.column_type)))
    print(c.execute(f"select * from '{f}' limit 2").df().to_string()[:600])
