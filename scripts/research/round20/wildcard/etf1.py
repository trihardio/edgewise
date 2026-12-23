"""Do hyped new ETFs lose after launch? Dead ones included: every fund that ever showed up in the SEC fails-to-deliver file (closing prices)."""
import duckdb, pandas as pd, numpy as np
from pathlib import Path
D = Path(__file__).resolve().parents[2] / "round19/us_factory/data"; c = duckdb.connect(); c.execute("set memory_limit='900MB'; set threads=2")
print(c.execute(f"describe select * from '{D}/ftd.parquet'").df()[["column_name", "column_type"]].values.tolist())
c.execute(f"create table f as select cusip, any_value(sym) sym, any_value(de) de, s::date s, median(p)::float p from '{D}/ftd.parquet' where p>0 and (de ilike '%ETF%' or de ilike '%EXCHANGE TRADED%' or de ilike '%ETN%') group by cusip, s")
c.execute(f"create table spy as select d::date d, c from '{D}/yh.parquet' where sym='SPY'")
f = c.execute("select f.*, spy.c spy from f join spy on f.s=spy.d order by cusip, s").df(); f["s"] = pd.to_datetime(f.s)
print("funds", f.cusip.nunique(), "rows", len(f), f.s.min(), f.s.max()); f.to_parquet(Path(__file__).parent / "data/etf_ftd.parquet")
