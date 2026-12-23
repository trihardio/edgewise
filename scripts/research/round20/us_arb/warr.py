"""SPAC warrants and SPAC rights, dead ones in (SEC fails-to-deliver closes, 2010 to Nov 2026). A name counts while its own description still says it is a shell. -> data/warr.parquet"""
import duckdb, numpy as np, pandas as pd, pathlib
H = pathlib.Path(__file__).parent; D = H / "data"; U = H.parents[1] / "round19/us_factory/data"
def load():
    f = D / "warr.parquet"
    if f.exists(): return pd.read_parquet(f)
    c = duckdb.connect(); c.execute("set memory_limit='700MB'; set threads=2")
    x = c.execute(f"""select cusip, s, sym, p::double p, q, de from '{U}/ftd.parquet' where p>0 and p<40 and (de like '%WT%' or de like '%WARR%' or de like '%WAR %' or de like '%RIGHT%' or de like '% RT%' or de like '%RTS%' or (length(sym)>=5 and right(sym,1) in ('W','R')) or sym like '%WS' or sym like '%.W%') order by cusip,s""").df()
    x["d"] = pd.to_datetime(x.s); x.to_parquet(f); return x
if __name__ == "__main__":
    x = load(); print(len(x), x.cusip.nunique()); a = x.groupby("cusip").agg(sym=("sym", "last"), de0=("de", "first"), de=("de", "last"), d0=("d", "min"), d1=("d", "max"), n=("p", "size"), p0=("p", "first"), hi=("p", "max"), last=("p", "last")); a["y"] = a.d0.dt.year
    sh = a.de0.str.contains("ACQ|SPAC|MERGER|BLANK|CAPITAL|HOLDINGS|CORP") & (a.n > 20); print("with 20+ prints", sh.sum(), a[sh].y.value_counts().sort_index().to_dict()); print(a[sh & (a.y > 2016)].sample(14, random_state=1).to_string(max_colwidth=34))
    x["dup"] = x.duplicated(["cusip", "d"]); print("dups", x.dup.sum())
