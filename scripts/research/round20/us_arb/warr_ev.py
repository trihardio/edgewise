"""Do cheap SPAC warrants and rights pay? One look at each name every quarter, bought at the next print, sold at the first print N days later. No later print: worth 0 (low case) or the last print (high case)."""
from warr import *
x = load(); x = x[x.de.str.contains("ACQ|SPAC|MERGER|BLANK")]; rt = x.sym.str.endswith("R") & x.de.str.contains("R[IG]*H*TS*|RYT|RTS"); kind = np.where(rt, "right", "warrant"); x = x.assign(kind=kind); n = x.groupby("cusip").p.transform("size"); x = x[n >= 8]
g = x.groupby("cusip"); m0 = g.p.transform("first"); x = x[((x.kind == "warrant") & (m0 < 5) | (x.kind == "right") & (m0 < 3))].reset_index(drop=True); print(x.groupby("kind").cusip.nunique().to_dict()); END = x.d.max(); rows = []
for cu, z in x.groupby("cusip"):
    d = z.d.values; p = z.p.values; k = z.kind.iloc[0]; last = -1e9
    for i in range(1, len(d) - 1):
        t = (d[i] - np.datetime64("2010-01-01")) / np.timedelta64(1, "D")
        if t - last < 91: continue
        if (d[i + 1] - d[i]) > np.timedelta64(30, "D"): continue
        last = t; e = i + 1
        for N in (60, 180, 365):
            if d[e] + np.timedelta64(N, "D") > END.to_datetime64(): continue
            j = np.searchsorted(d, d[e] + np.timedelta64(N, "D")); hi = p[min(j, len(d) - 1)] / p[e] - 1; lo = hi if j < len(d) else (-1 if (END - pd.Timestamp(d[-1])).days > 60 else hi); rows.append((cu, k, pd.Timestamp(d[e]), p[i], p[e], N, hi, lo, (t - (d[0] - np.datetime64("2010-01-01")) / np.timedelta64(1, "D"))))
r = pd.DataFrame(rows, columns="cusip kind d sig px N hi lo age".split()); r["y"] = r.d.dt.year; r.to_parquet(D / "warr_ev.parquet"); r["b"] = pd.cut(r.sig, [0, .05, .1, .2, .4, .8, 1.5, 40])
for k in ("warrant", "right"):
    q = r[(r.kind == k)]; print(k); print(q.groupby(["N", "b"], observed=True)[["hi", "lo"]].agg(["mean", "median", "size"]).round(2).to_string())
    print(q[q.N == 180].groupby("y")[["hi", "lo"]].agg(["mean", "median", "size"]).round(2).to_string())
