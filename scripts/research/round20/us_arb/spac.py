"""Blank-check shells (SPACs) bought at or under their cash per share, dead ones in: SEC fails-to-deliver closes, 2010 to Nov 2026.
A row counts only while its own description says ACQUISITION, so names that finished a merger leave by themselves. -> data/spac.parquet"""
import duckdb, numpy as np, pandas as pd, pathlib
H = pathlib.Path(__file__).parent; D = H / "data"; U = H.parents[1] / "round19/us_factory/data"
def load():
    f = D / "spac.parquet"
    if f.exists(): return pd.read_parquet(f)
    c = duckdb.connect(); c.execute("set memory_limit='700MB'; set threads=2")
    x = c.execute(f"""select cusip, s, sym, p::double p, de from '{U}/ftd.parquet' where p between 1 and 60 and (de like '%ACQ%' or de like '%SPAC%' or de like '%MERGER CORP%' or de like '%BLANK%')
        and not (de like '%UNIT%' or de like '% UT%' or de like '%WT%' or de like '%WTS%' or de like '%WARR%' or de like '%RIGHT%' or de like '% RT%' or de like '%ETF%' or de like '%NOTE%') and not (length(sym)=5 and right(sym,1) in ('U','W','R')) and sym not like '%.%' order by cusip,s""").df()
    x["d"] = pd.to_datetime(x.s); g = x.groupby("cusip"); x["k"] = g.cumcount(); m = x[x.k < 12].groupby("cusip").p.agg(["median", "min", "max", "size"]); ok = m[(m["median"].between(9.4, 10.6)) & (m["max"] / m["min"] < 1.12) & (m["size"] == 12)].index
    x = x[x.cusip.isin(ok)].reset_index(drop=True); x.to_parquet(f); return x
if __name__ == "__main__":
    x = load(); g = x.groupby("cusip"); a = g.agg(sym=("sym", "last"), de=("de", "last"), d0=("d", "min"), d1=("d", "max"), n=("p", "size"), p0=("p", "first"), hi=("p", "max"), last=("p", "last"))
    print(len(a), "shells; first print by year", a.d0.dt.year.value_counts().sort_index().to_dict()); print("prints a session alive %.2f" % (a.n / ((a.d1 - a.d0).dt.days * 252 / 365)).median())
    print("last print: under 9.5 %.2f, 9.5-11 %.2f, over 11 %.2f; ever over 11: %.2f, over 12: %.2f, over 15: %.2f" % ((a["last"] < 9.5).mean(), a["last"].between(9.5, 11).mean(), (a["last"] > 11).mean(), (a.hi > 11).mean(), (a.hi > 12).mean(), (a.hi > 15).mean()))
    x["q"] = x.d.dt.to_period("Q"); y = x[x.k >= 12]; print(y[y.p.between(9, 11.5)].groupby(y.d.dt.year).p.describe()[["count", "25%", "50%", "75%"]].round(2).T.to_string())
    print(a.sample(8, random_state=2).to_string())
