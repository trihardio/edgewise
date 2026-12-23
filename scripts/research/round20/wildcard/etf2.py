"""New-fund fade: how do ETFs do against SPY after launch, by how hot their theme ran before launch? Dead funds included (price only, both sides)."""
from pathlib import Path
import numpy as np, pandas as pd
D = Path(__file__).parent / "data"; f = pd.read_parquet(D / "etf_ftd.parquet"); f["de"] = f.de.fillna("").str.upper()
lev = f.de.str.contains(r"\b(?:2X|3X|1\.5X|1\.25X|-1X|ULTRA|ULTRAPRO|BULL|BEAR|SHORT|INVERSE|LEVERAGED|DAILY)\b"); inc = f.de.str.contains(r"INCOME|YIELD|COVERED|PREMIUM|BOND|TREAS|MUNI|CORP|DURATION|FLOAT|DIVID|TERM|BUFFER|TARGET|LOAN|CLO|MORTG|AGG"); 
f = f[~inc]; f["lev"] = lev; ap = pd.Series(np.sort(f.s.unique())); r = []
for c, d in f.groupby("cusip"):
    if d.s.iloc[0] < pd.Timestamp("2010-06-01") or len(d) < 15: continue
    s = d.set_index("s").p; q = d.set_index("s").spy; j = np.log(s).diff(); lvl = bool(d.lev.iloc[0])
    if (j.abs() > (1.2 if lvl else .4)).any(): s = s[: j.abs().gt(1.2 if lvl else .4).idxmax()].iloc[:-1]; q = q.reindex(s.index)
    if len(s) < 15: continue
    t0 = s.index[0]; e = dict(sym=d.sym.iloc[0], de=d.de.iloc[0][:40], t0=t0, lev=lvl, n120=int((s.index <= t0 + pd.Timedelta(days=120)).sum()), dead=s.index[-1])
    def at(k):
        t = t0 + pd.Timedelta(days=k); x = s[(s.index >= t - pd.Timedelta(days=5)) & (s.index <= t + pd.Timedelta(days=25))]; return (x.iloc[0], q[x.index[0]]) if len(x) else None
    a = at(60)
    if a is None: continue
    e["pre"] = np.log(a[0] / s.iloc[0]) - np.log(a[1] / q.iloc[0])
    for k in (150, 240, 425, 790):
        b = at(k)
        if b is None and s.index[-1] < t0 + pd.Timedelta(days=k) and s.index[-1] > t0 + pd.Timedelta(days=60) and k > 200 and s.index[-1] < pd.Timestamp("2026-06-01"): b = (s.iloc[-1], q.iloc[-1])   # stopped printing: last price
        if b: e[f"x{k}"] = b[0] / a[0] - b[1] / a[1]
    r.append(e)
e = pd.DataFrame(r); e.to_parquet(D / "etf_ev.parquet"); C = ["x150", "x240", "x425", "x790"]
def show(x, tag):
    g = x.groupby(x.t0.dt.to_period("Q"))[C].mean(); print(f"{tag:26s} n {len(x):4d} " + " ".join(f"{c} {100*g[c].mean():+.1f}({g[c].mean()/g[c].std()*g[c].notna().sum()**.5:+.1f}) med {100*x[c].median():+.1f}" for c in C))
for l in (False, True):
    z = e[e.lev == l]; show(z, f"lev={l} all"); show(z[z.n120 >= 25], f"lev={l} popular"); show(z[z.pre > .05], f"lev={l} up since launch"); show(z[z.pre < -.05], f"lev={l} down since launch")
z = e[~e.lev & (e.n120 >= 15)]
for y, g in z.groupby(z.t0.dt.year): show(g, f"unlevered popular {y}")
