"""Which companies are in the daily table: history by year, and how many series end before December 2026."""
import duckdb, pandas as pd
from pathlib import Path
D = Path(__file__).resolve().parent / "data"; Y = D.parents[2] / "round19/us_factory/data/yh.parquet"; c = duckdb.connect()
print(c.sql(f"select year(d) y, count(distinct sym) s, round(avg((o=h and h=l and l=c)::int),3) flat, round(avg((o=c)::int),3) oc from '{Y}' where v>0 group by 1 order by 1").df().T.to_string())
p = c.sql(f"select year(d) y, sym, max(d) mx from '{D}/panel.parquet' where adv>=5e7 group by 1,2").df(); last = c.sql(f"select sym, max(d) e from '{Y}' where v>0 group by 1").df(); p = p.merge(last, on="sym"); p["dead"] = p.e < pd.Timestamp(2026, 12, 1)
print("companies at $50m+ a day, and those whose prices end before December 2026"); print(p.groupby("y").agg(n=("sym", "size"), dead=("dead", "sum")).T.to_string())
print(p[p.dead & (p.y >= 2021)].drop_duplicates("sym").sort_values("e").tail(25)[["sym", "e"]].to_string())
