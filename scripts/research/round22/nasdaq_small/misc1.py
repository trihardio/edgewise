"""Reverse splits (effective day seen in the price), small new listings around the lock-up end, small spin-offs: what the stock does afterwards, loss-free ends for the bad ones, repaired ends for the good ones, minus IWM, no daily rebalancing"""
from ph import *
IW = np.r_[0, np.cumsum(np.log1p(B["IWM"]))]
def ev(j, k, hs, good=False):
    o = []
    for a, s in zip(j, k):
        if s < 30 or s + 1 >= T or s > LAST[a]: continue
        c = np.array(clong(a) if good else CS[:, a], "f8"); m = float(MC[s - 1, a]); p = float(pd.Series(np.array(P[max(0, s - 10):s, a])).ffill().values[-1]); d = {"j": a, "k": s, "mc": m, "p": p}
        for h in hs: x = min(s + 1 + h, T); d[f"z{h}"] = np.expm1(c[x] - c[s + 1]) - np.expm1(IW[x] - IW[s + 1]) if s + 1 + h <= T else np.nan
        o.append(d)
    return pd.DataFrame(o)
def show(nm, e, hs):
    print(f"{nm:44s} n{len(e):5d}", " ".join("%d:%.1f(%.1f)" % (h, 100 * cm(e[f"z{h}"], e.k)[0], cm(e[f"z{h}"], e.k)[1]) for h in hs), "| med", " ".join("%.0f" % (100 * e[f"z{h}"].median()) for h in hs), "| lose %.0f%%" % (100 * (e[f"z{hs[-1]}"].dropna() < 0).mean()), flush=True)
jj, kk, ra = [], [], []
for j in range(N):
    p = np.array(P[:, j], "f8"); i = np.flatnonzero(np.isfinite(p))
    if len(i) < 60: continue
    r = np.array(CS[:, j], "f8"); f = np.log(p[i][1:] / p[i][:-1]) - (r[i[1:] + 1] - r[i[:-1] + 1]); w = np.flatnonzero(f > np.log(1.9)); jj += [j] * len(w); kk += (i[1:][w]).tolist(); ra += np.exp(f[w]).tolist()
e = ev(jj, np.array(kk) + 1, (21, 63, 126, 252)); print("reverse splits seen", len(jj)); e = e[e.p >= 1]
for lo, hi in ((0, 1.5e7), (1.5e7, 5e7), (5e7, 3e8), (3e8, 2e9)): show(f"reverse split, cap {lo/1e6:.0f}-{hi/1e6:.0f}m (cap may be stale)", e[(e.mc >= lo) & (e.mc < hi)], (21, 63, 126, 252))
i = pd.read_parquet(F19 / "ipo.parquet"); i = i[i.p >= 2]
for nm, a in (("21 sessions after the first price", 21), ("10 sessions before the lock-up ends", None), ("5 sessions after the lock-up ends", -1)):
    k = i.fp + 21 if a == 21 else i.e - 10 if a is None else i.e + 5; k = k.astype(int)
    for lo, hi in ((0, 1e8), (1e8, 3e8), (3e8, 1e9)): q = i[(i.mc >= lo) & (i.mc < hi)]; show(f"IPO ${lo/1e6:.0f}-{hi/1e6:.0f}m, {nm}"[:44], ev(q.j.values, k[q.index].values, (21, 63, 126, 252)), (21, 63, 126, 252))
f = duckdb.sql(f"select cik, min(fd)::date d from '{F19}/cat.parquet' where form in ('10-12B') group by 1").df(); f["j"] = f.cik.map(JX); f = f.dropna(); f["j"] = f.j.astype(int); fp = np.array([np.flatnonzero(np.isfinite(np.array(P[:, j])))[:1].sum() for j in f.j]); kd = np.searchsorted(days, f.d.values.astype("datetime64[D]")); u = (fp > 30) & (fp - kd > 0) & (fp - kd < 300)
q = ev(f.j.values[u], fp[u] + 21, (63, 126, 252, 504), True)
for lo, hi in ((0, 3e8), (3e8, 1e9), (1e9, 1e12)): show(f"spin-off ${lo/1e6:.0f}-{hi/1e6:.0f}m, 21 sessions in", q[(q.mc >= lo) & (q.mc < hi)], (63, 126, 252, 504))
