"""Crowd clock: delay, other markets (same rule, nothing re-chosen), real TQQQ, and as a change to round 19's Engine A."""
from clock2 import *
def z_own(u, n, m=500): f = P["flow"][u] / G[u].shift(1); x = f.rolling(n, min_periods=max(2, n // 2)).sum(); return (x - x.rolling(m, min_periods=120).mean()) / x.rolling(m, min_periods=120).std()
def avgpos(zf): return sum(pos(zf(n), th, lv, h) for n, th, lv, h in itertools.product((5, 10, 20, 40), (.25, .5, 1), LV, (1, 5))) / (4 * 3 * len(LV) * 2)
def m2(w, t, lag=0): R = oo[t]; w = w.shift(lag); return (w * R + (1 - w) * rf - (w - 1).clip(lower=0) * .005 / 252 - w.diff().abs() * 5e-4)
idx = avgpos(lambda n: z_("index", n))
for lag in (0, 1, 2, 5, 10): x = m2(idx, "NDX", lag)["2008":"2026-12-18"]; print("QQQ, fill delayed by", lag, "days: alpha", nw(x - rf.reindex(x.index), (oo.NDX - rf).reindex(x.index)))
rows = []
for u in U:
    w = avgpos(lambda n: z_own(u, n)); x = m2(w, u)["2008":"2026-12-18"].dropna(); hx = (oo[u] - rf).reindex(x.index); e = x - rf.reindex(x.index); y = m2(idx, u)["2008":"2026-12-18"].dropna(); rows.append((u, GROUP[u], *nw(e, hx), nw(e[:"2016"], hx[:"2016"])[1], nw(e["2017":], hx["2017":])[1], *nw(y - rf.reindex(y.index), (oo[u] - rf).reindex(y.index))[:2]))
t = pd.DataFrame(rows, columns="u grp alpha t beta t08_16 t17_26 a_idxclock t_idxclock".split()); t.to_csv(D / "clock_own.csv", index=False); print(t.sort_values("t", ascending=False).to_string(index=False))
