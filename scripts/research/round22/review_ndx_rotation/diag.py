"""Which source holds a price for each membership spell, and do the sources agree?"""
from pathlib import Path
import duckdb, numpy as np, pandas as pd
D = Path(__file__).resolve().parent; O = D.parents[1] / "round19/us_factory/data"; c = duckdb.connect(); c.execute("set memory_limit='700MB'")
s = pd.read_csv(D / "data/spells.csv", parse_dates=["a", "b"]); s = s[s.b > "2010-06-01"].reset_index(drop=True)
Q = pd.read_parquet(D / "data/yh/QQQ.parquet"); days = Q.index; print("QQQ", days[0], days[-1], len(days))
al = {"FI": ["FISV"], "NLOK": ["GEN", "SYMC"], "FB": ["META"], "META": ["META", "FB"], "TCOM": ["TCOM", "CTRP"], "BKNG": ["BKNG", "PCLN"], "WTW": ["WTW", "WLTW"], "QRTEA": ["QRTEA", "QVCA", "QVCGA", "LINTA"], "QVCGA": ["QVCGA", "QRTEA", "QVCA", "LINTA"], "KRFT": ["KRFT", "KFT", "MDLZ"]}
tk = sorted({x for t in s.tk for x in [t, *al.get(t, [])]}); c.register("w", pd.DataFrame({"tk": tk}))
y = c.execute(f"select y.sym s, y.d::timestamp d, y.o::double o, y.c::double c, y.v::double v from '{O}/yh.parquet' y join w on y.sym=w.tk order by 1,2").df()
b = c.execute(f"select y.symbol s, y.report_date::date::timestamp d, y.open::double o, y.close::double c, y.volume::double v from '{O}/defeatbeta/data/US/stock_prices.parquet' y join w on y.symbol=w.tk where y.report_date>='2008-01-01' order by 1,2").df()
y.to_parquet(D / "data/src_yh.parquet"); b.to_parquet(D / "data/src_db.parquet")
for n in ("dividend", "split"):
    c.execute(f"select e.* from '{O}/defeatbeta/data/US/stock_{n}_events.parquet' e join w on e.symbol=w.tk").df().to_parquet(D / f"data/src_{n}.parquet")
c.execute(f"select e.* from '{O}/defeatbeta/data/US/stock_shares_outstanding.parquet' e join w on e.symbol=w.tk").df().to_parquet(D / "data/src_shares.parquet")
Y = {k: g.drop_duplicates("d").set_index("d") for k, g in y.groupby("s")}; B = {k: g.drop_duplicates("d").set_index("d") for k, g in b.groupby("s")}
F = {p.stem: pd.read_parquet(p) for p in (D / "data/yh").glob("*.parquet")}
row = []
for r in s.itertuples():
    w = days[(days >= max(r.a, pd.Timestamp("2010-06-01")) - pd.Timedelta(days=370)) & (days < r.b)]; w = w[w >= "2009-06-01"]; x = {"tk": r.tk, "a": r.a.date(), "b": r.b.date() if r.b.year < 2090 else "", "n": len(w)}
    got = {}
    for k, S in (("f", F), ("y", Y), ("d", B)):
        best = None
        for t in [r.tk, *al.get(r.tk, [])]:
            if t in S:
                q = S[t]["close" if k == "f" else "c"].reindex(w); q = q.where(q > 0)
                if best is None or q.notna().sum() > best[1].notna().sum(): best = (t, q)
        x[k] = round(best[1].notna().mean(), 3) if best else 0.; x[k + "t"] = best[0] if best else ""
        if best: got[k] = best[1].pct_change(fill_method=None)
    for a, e in (("f", "y"), ("f", "d"), ("y", "d")):
        if a in got and e in got: d = (got[a] - got[e]).abs(); x[a + e] = int((d > .02).sum())
    row.append(x)
t = pd.DataFrame(row); t.to_csv(D / "data/diag.csv", index=False)
for t0, S, k in (("AAPL", F, "close"), ("AAPL", F, "adj_close"), ("AAPL", Y, "c"), ("AAPL", B, "c"), ("CMCSA", F, "close"), ("CMCSA", Y, "c"), ("CMCSA", B, "c")): print(t0, k, [round(float(S[t0][k].get(pd.Timestamp(d), np.nan)), 2) for d in ("2012-06-01", "2016-06-01", "2024-01-03")])
print("fresh fails, other source ok:"); print(t[(t.f < .97)].to_string(max_rows=90))
