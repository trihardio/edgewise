"""Second source of share counts (Yahoo history in the round 19 copy) against cover pages; and which big Nasdaq names have no market value."""
from panel import *
import duckdb
c = duckdb.connect(); c.execute("set memory_limit='700MB'; set threads=2"); f = U / "defeatbeta/data/US/stock_shares_outstanding.parquet"
print(c.execute(f"describe select * from '{f}'").df()[["column_name", "column_type"]].values.tolist())
print(c.execute(f"select year(report_date::date) y, count(*) n, count(distinct symbol) s from '{f}' group by 1 order by 1").df().to_string(index=False))
for s in ("GOOGL", "ASML", "PDD", "NVDA", "LIN", "SPLK", "SPCX", "CRWV", "NBIS"): print(s, c.execute(f"select * from '{f}' where symbol='{s}' order by report_date").df().iloc[[0, -1]].values.tolist() if c.execute(f"select count(*) from '{f}' where symbol='{s}'").fetchone()[0] else None)
p = U / "defeatbeta/data/US/stock_profile.parquet"; print(c.execute(f"describe select * from '{p}'").df()["column_name"].tolist()); print(c.execute(f"select * from '{p}' where symbol='NVDA'").df().iloc[0].to_dict().__str__()[:500])
q = pd.read_csv(D / "nasdaqlisted.txt", sep="|"); q = q[(q.ETF == "N") & (q["Test Issue"] == "N")]; print(len(q), q["Market Category"].value_counts().to_dict())
