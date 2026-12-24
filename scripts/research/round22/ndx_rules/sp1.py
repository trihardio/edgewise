"""S&P joiners and leavers around the notice (new: round 20 only had the effective day)."""
from panel import *
v = pd.read_parquet(D / "sp_events.parquet"); v = v[(v.eff >= "2010-06-01") & (v.eff <= "2026-12-01")].copy()
v["j"] = [col(t, e) for t, e in zip(v.t, v.eff)]; print("mapped", round((v.j >= 0).mean(), 3))
key = {}
for r in v.itertuples(): key.setdefault((r.side, r.t), []).append((r.eff, r.ix))
def other(r):
    o = [i for d, i in key.get(("rem" if r.side == "add" else "add", r.t), []) if abs((d - r.eff).days) <= 10 and i != r.ix]; return o[0] if o else "out"
v["via"] = [other(r) for r in v.itertuples()]; v = v[(v.j >= 0)].copy(); v["e"] = [ix(d) for d in v.eff]; v["a"] = [ix(d, "right") if d == d else -1 for d in v.ann]
B = {"500": etf("SPY"), "400": etf("IWM"), "600": etf("IWM")}
W = [("pre20", -20, 0, "a"), ("post5", 0, 5, "e"), ("post20", 0, 20, "e"), ("post60", 0, 60, "e"), ("post250", 0, 250, "e")]; rows = []
for r in v.itertuples():
    b = B[r.ix]; o = {}
    for k, x, y, w in W:
        c = r.a if w == "a" else r.e
        if c < 25 or (w == "a" and r.a < 0): continue
        lo, hi = c + x, min(c + y, T)
        if lo >= T or LAST[r.j] < lo + 1: continue
        o[k] = np.prod(1 + np.nan_to_num(R[lo:hi, r.j])) - np.prod(1 + b[0][lo:hi])
    if 25 < r.a < r.e and r.a < T and LAST[r.j] >= min(r.e, T) - 1:
        a, e = r.a, min(r.e, T); q, n, i = legs(r.j, a, e); op = np.isfinite(O[a, r.j])
        if op: o["night"] = n[0] - b[1][a]; o["day1"] = i[0] - b[2][a]; o["open_eve"] = (1 + i[0]) * np.prod(1 + q[1:]) - (1 + b[2][a]) * np.prod(1 + b[0][a + 1:e])
        o["c1_eve"] = np.prod(1 + q[1:]) - np.prod(1 + b[0][a + 1:e]); o["days"] = e - a
    rows.append(o)
v = pd.concat([v.reset_index(drop=True), pd.DataFrame(rows)], axis=1); v.to_parquet(D / "sp_win.parquet"); C = ["pre20", "night", "day1", "open_eve", "c1_eve", "post5", "post20", "post60", "post250"]
def show(x, tag):
    if len(x) < 12: return
    m = x.groupby("eff")[C].mean(); print(f"{tag:26s} n{len(x):4d} d{len(m):3d} " + " ".join(f"{k} {1e2*m[k].mean():+.1f}({m[k].mean()/m[k].std()*m[k].count()**.5:+.1f},{100*(x[k].dropna()>0).mean():.0f}%)" for k in C))
for s in ("add", "rem"):
    for i in ("500", "400", "600"):
        for q in ("out", "500", "400", "600"):
            g = v[(v.side == s) & (v.ix == i) & (v.via == q)]; g = g[~g.deal] if s == "rem" else g
            for y0, y1 in ((2010, 2018), (2019, 2026)): show(g[g.eff.dt.year.between(y0, y1)], f"{s} {i} via {q} {y0}-{y1}")
