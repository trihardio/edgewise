"""Corrected scorecard: names with no high/low data pay the median measured spread of their own size group, not of all stocks. Saves the daily returns."""
import warnings; warnings.filterwarnings("ignore")
from ins_stress import *
q = pd.cut(x.mc, [0, 1e8, 3e8, 1e9, np.inf], labels=False); med = x.groupby(q).hs.median(); print("half-spread median by cap group %", (100 * med).round(2).to_dict(), "dead names' median cap $m", round(x.mc[x.hs.isna()].median() / 1e6), "others", round(x.mc[x.hs.notna()].median() / 1e6))
x["cM"] = .0005 + np.maximum(x.half, x.hs.fillna(q.map(med).astype(float))); r = go(x, S); print("CORRECTED", st(r), years(r), alpha(r), "| 2x", st(go(x, S, mult=2)), "| at the close", st(go(x, S, late=True)))
pd.DataFrame({"date": days[mm], "ret": r[mm].round(6)}).to_csv(O.parent / "returns_insider_scorecard_corrected.csv", index=False)
v = sr * (r[mm].std() / sr[mm].std()); print("SPY same period", st(sr), "SPY at the book's volatility", st(v))
print(duckdb.sql(f"select d,o,c,v from '{L}/yh.parquet' where sym='SAVA' and d between '2019-12-17' and '2020-01-10' order by d").df().round(2).to_string()); print(duckdb.sql(f"select s,p from '{L}/ftd.parquet' where sym='SAVA' and s between '2019-12-19' and '2020-01-08' order by s").fetchall()); print(duckdb.sql(f"select d,ins,sh,px,e1 from '{O}/fil.parquet' where tk='SAVA' and d between '2019-12-01' and '2019-12-31'").fetchall())
