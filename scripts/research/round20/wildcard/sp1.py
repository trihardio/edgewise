"""What happens after a stock is thrown out of (or let into) an S&P index? Survivor-free panel of round 19 (us_factory)."""
import runpy, sys
from pathlib import Path
H = Path(__file__).parent; runpy.run_path(str(H / "sp_parse.py"))
sys.path.insert(0, str(H.parents[1] / "round19/us_factory"))
import numpy as np, pandas as pd, lib
D = H / "data/sp"; c = pd.read_parquet(D / "changes.parquet"); c = c[(c.date >= "2010-01-04")]
tk = pd.read_parquet(lib.D / "tk.parquet"); tk["t"] = tk.tk.str.replace(r"[^A-Z]", "", regex=True); tk["a"] = pd.to_datetime(tk.a); tk["b"] = pd.to_datetime(tk.b)
iwm, spy = lib.etf("IWM"), lib.etf("SPY"); ck = {k: j for j, k in enumerate(lib.ciks)}; Y = pd.Timedelta(days=400)
def cik(t, d):
    x = tk[(tk.t == re_(t)) & (tk.a <= d + Y) & (tk.b >= d - Y)]
    x = x[x.cik.isin(ck)]; return None if x.empty else ck[x.sort_values("n").cik.iloc[-1]]
import re
re_ = lambda s: re.sub(r"[^A-Z]", "", s)
rows = []
for side in ("rem", "add"):
    for r in c[c[side] != ""].itertuples():
        j = cik(getattr(r, side), r.date)
        if j is None: rows.append(dict(side=side, ix=r.ix, date=r.date, t=getattr(r, side), j=-1, deal=r.deal)); continue
        rows.append(dict(side=side, ix=r.ix, date=r.date, t=getattr(r, side), j=j, deal=r.deal, i=int(np.searchsorted(lib.days, np.datetime64(r.date.date())))))
e = pd.DataFrame(rows); other = c.groupby("add").apply(lambda x: list(zip(x.date, x.ix)), include_groups=False).to_dict()
e["to"] = [next((ix for d, ix in other.get(t, []) if abs((d - dt).days) <= 10 and ix != i0), "out") if s == "rem" else "" for t, dt, i0, s in zip(e.t, e.date, e.ix, e.side)]
e.to_parquet(D / "ev.parquet"); print("mapped", (e.j >= 0).groupby([e.side, e.ix]).mean().round(2).to_dict())
G = e[e.j >= 0].copy(); H_ = [(-21, 0), (1, 6), (1, 22), (1, 64), (1, 127), (1, 253)]
for a, b in H_:
    x = []
    for r in G.itertuples():
        i = int(r.i); lo, hi = i + a, min(i + b, lib.T)
        if lo < 0 or lo >= lib.T or lib.LAST[r.j] < lo: x.append(np.nan); continue
        q = np.asarray(lib.R[lo:hi, r.j]); x.append(np.prod(1 + q) - np.prod(1 + iwm[lo:hi]))
    G[f"{a}:{b}"] = x
G.to_parquet(D / "ev_ret.parquet"); C = [f"{a}:{b}" for a, b in H_]
def show(x, tag):
    if len(x) < 8: return
    m = x.groupby(x.date.dt.to_period("M"))[C].mean(); print(f"{tag:34s} n {len(x):4d} mo {len(m):3d} " + " ".join(f"{k} {1e2*m[k].mean():+.1f}({m[k].mean()/m[k].std()*len(m)**.5:+.1f}) med {1e2*x[k].median():+.1f}" for k in C))
for s in ("rem", "add"):
    for ix in ("500", "400", "600"): show(G[(G.side == s) & (G.ix == ix) & ~G.deal], f"{s} {ix} no deal")
R = G[(G.side == "rem") & ~G.deal]
for (ix, to), g in R.groupby(["ix", "to"]): show(g, f"rem {ix}->{to}")
R = R.drop_duplicates(["t", "date"])
for y, g in R.groupby(R.date.dt.year): show(g, f"rem all {y}")
