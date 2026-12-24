"""Holding shares only while New York is open earns nothing. Turn that loser round: hedge a stock book only in those hours."""
from us import *
c = duckdb.connect(); c.execute("set memory_limit='500MB'; set threads=2")
for s in ("IWM", "QQQ", "SPY"):
    x = c.execute(f"select d,o,c from '{U}/yh.parquet' where sym='{s}' order by d").df().drop_duplicates("d").set_index("d"); x.index = pd.to_datetime(x.index); r = lib.etf(s); r = pd.Series(r, pd.to_datetime(days))
    day = (x.c / x.o - 1).reindex(r.index); ngt = (1 + r) / (1 + day) - 1; y = r.index.year
    print(s, "day session % a year:", (day.groupby(y).sum() * 100).round(0).astype(int).to_dict()); print("   night:", (ngt.groupby(y).sum() * 100).round(0).astype(int).to_dict())
    print(f"   mean day {day.mean()*1e4:.2f}bp night {ngt.mean()*1e4:.2f}bp, share of variance in the day {day.var()/(day.var()+ngt.var()):.2f}")
