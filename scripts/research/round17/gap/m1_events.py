"""One-minute triggers from cache/m1a_<mode> parts. Usage: m1_events.py design|sealed
Decision on a closed minute in which BOTH legs traded at least $5k; fill at the next minute's open (o) and, as a harder fill, at the mean of
that minute's open/high/low/close (v). Writes cache/m1in_<mode>.parquet (perp above spot, first minute past X, 60 minutes apart) and
cache/m1out_<mode>.parquet (perp below spot: first minute of each hour past -X)."""
import sys
import numpy as np
import pandas as pd
from common import H

mode = sys.argv[1]
MINQ = 5e3
IN, OUT = [], []
for f in sorted((H / "cache").glob("m1a.part*" if mode == "design" else "m1b.part*")):
    d = pd.read_parquet(f)
    n = len(d) // 1440
    assert len(d) == n * 1440
    A = {k: d[k].to_numpy().reshape(n, 1440) for k in "po ph pl pc pq so sh sl sc sq".split()}
    sym, t0 = d.sym.to_numpy()[::1440], d.t.to_numpy()[::1440]
    g = A["pc"] / A["sc"] - 1
    ok = np.isfinite(g) & (A["pq"] >= MINQ) & (A["sq"] >= MINQ)
    vp, vs = (A["po"] + A["ph"] + A["pl"] + A["pc"]) / 4, (A["so"] + A["sh"] + A["sl"] + A["sc"]) / 4
    can = np.isfinite(A["po"]) & np.isfinite(A["so"])
    for x in (.0075, .01, .015, .02, .03):
        for i in range(n):
            last = -999
            for t in np.flatnonzero(ok[i, :1439] & (g[i, :1439] > x) & (g[i, :1439] < .3)):
                if t - last >= 60 and can[i, t + 1]:
                    IN.append((x, sym[i], t0[i] + np.timedelta64(t + 1, "m"), g[i, t], A["so"][i, t + 1], A["po"][i, t + 1], vs[i, t + 1], vp[i, t + 1], A["sq"][i, t], A["pq"][i, t]))
                    last = t
    for x in (.0075, .01, .015, .02, .03):
        m = ok[:, :1439] & (g[:, :1439] < -x) & can[:, 1:]
        for i, t in zip(*np.nonzero(m)):
            if not m[i, t - t % 60:t].any():
                k = min(t + 6, 1439)                             # five more minutes late (same minute when a leg did not trade then)
                k = k if can[i, k] else t + 1
                OUT.append((x, sym[i], t0[i] + np.timedelta64(t + 1, "m"), g[i, t], A["so"][i, t + 1], A["po"][i, t + 1], vs[i, t + 1], vp[i, t + 1], A["sq"][i, t], A["pq"][i, t],
                            A["sl"][i, t + 1], A["ph"][i, t + 1], vs[i, k], vp[i, k]))
c = "x sym t g so po vso vpo sq pq".split()
for n, L in (("in", IN), ("out", OUT)):
    q = pd.DataFrame(L, columns=c + ["wso", "wpo", "lso", "lpo"][: len(L[0]) - len(c)])
    q["t"] = pd.DatetimeIndex(q.t).tz_localize("UTC") if q.t.dt.tz is None else q.t
    q.to_parquet(H / f"cache/m1{n}_{mode}.parquet", index=False)
    print(n, q.groupby("x").agg(n=("g", "size"), coins=("sym", "nunique"), at_close=("g", "mean")).assign(next_open=(q.po / q.so - 1).groupby(q.x).mean(), next_mean=(q.vpo / q.vso - 1).groupby(q.x).mean()).round(4).to_string())
