"""Orientation: excess return over QQQ around notice and effective day."""
from data import *
v = events(); print("no column:", v[v.n < 0][["eff", "t", "side"]].values.tolist()); qo, qi = etf_oc("QQQ"); v = v[(v.n >= 0) & ~v.deal & (v.a > 0)].copy()
print("QQQ check: max |on*id - r|", np.nanmax(np.abs((1 + qo) * (1 + qi) - 1 - qqq)).round(4))
def cum(n, a, b):
    """excess, close of day a-1 to close of day b-1 (days a..b-1)"""
    a, b = max(a, 1), min(b, T)
    if a >= b: return np.nan
    q = np.isfinite(P[a:b, n]).mean()
    return np.prod(1 + R[a:b, n]) - np.prod(1 + qqq[a:b]) if q > .7 else np.nan
W = {"20 before notice": lambda r: cum(r.n, r.a - 20, r.a), "night after notice": lambda r: ON[r.a, r.n] - qo[r.a] if r.a < T else np.nan, "day 1 open to close": lambda r: ID[r.a, r.n] - qi[r.a] if r.a < T else np.nan,
     "close 1 to eve": lambda r: cum(r.n, r.a + 1, r.e), "last day (eve)": lambda r: cum(r.n, r.e - 1, r.e), "open 1 to eve": lambda r: (1 + ID[r.a, r.n]) * np.prod(1 + R[r.a + 1:r.e, r.n]) - (1 + qi[r.a]) * np.prod(1 + qqq[r.a + 1:r.e]) if r.a < T else np.nan,
     "eff day": lambda r: cum(r.n, r.e, r.e + 1), "eff 5": lambda r: cum(r.n, r.e, r.e + 5), "eff 20": lambda r: cum(r.n, r.e, r.e + 20), "eff 60": lambda r: cum(r.n, r.e, r.e + 60), "eff 125": lambda r: cum(r.n, r.e, r.e + 125), "eff 250": lambda r: cum(r.n, r.e, r.e + 250)}
for k, f in W.items(): v[k] = [f(r) for r in v.itertuples()]
v.to_parquet(D / "ev_win.parquet"); v["y"] = v.eff.str[:4].astype(int); v["g"] = v.kind.replace({"quarter": "swap", "fast": "swap"})
def show(x, tag):
    print(f"\n{tag}: {len(x)} names, {x.eff.nunique()} dates")
    for k in W:
        m = x.groupby("eff")[k].mean().dropna(); 
        if len(m) > 2: print(f"  {k:20s} mean {1e2*m.mean():+6.2f}% t {m.mean()/m.std()*len(m)**.5:+5.1f} median {1e2*x[k].median():+6.2f}% up {100*(x[k].dropna()>0).mean():3.0f}% n {x[k].notna().sum()}")
for g in ("annual", "swap"):
    for s in ("add", "rem"):
        for a, b in ((2010, 2018), (2019, 2026)): show(v[(v.g == g) & (v.side == s) & v.y.between(a, b)], f"{g} {s} {a}-{b}")
