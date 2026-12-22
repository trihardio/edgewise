"""Can the crash gap be seen coming? Daily grid at 00:00, liquid coins, odd quarters. Target: hold a pair for 3 days, leave at the next open after the first
hourly close with the perp 1%+ below spot (premium agrees), else at day 3. Gross of cost, by quintile of what was known at 00:00."""
import numpy as np
import pandas as pd
from common import H, Panel, roll_med_daily

P = Panel("design", "po pc so sc pq sq pr fr")
lo = np.load(H / "cache/plow_design.npz")["lo"]
g = P.pc / P.sc - 1
liq = (np.nan_to_num(roll_med_daily(P.pq)) >= 5e6) & (np.nan_to_num(roll_med_daily(P.sq)) >= 1e6)
hit = (g < -.01) & (P.pr < -.005)
T, n, HZ = np.arange(24 * 60, len(P.idx) - 80, 24), P.pc.shape[1], 72
cum = lambda x: np.nancumsum(np.nan_to_num(x), 0)  # noqa: E731
r = np.log(P.pc[1:] / P.pc[:-1])
C2, CH, CL, CF = cum(np.vstack([np.zeros(n), r]) ** 2), cum(hit), cum(lo < -.015), cum(P.fr)
F = dict(vol7=C2[T - 1] - C2[T - 169], hits30=CH[T - 1] - CH[T - 721], low30=CL[T - 1] - CL[T - 721], low3=CL[T - 1] - CL[T - 73], fund7=CF[T - 1] - CF[T - 169], fund1=CF[T - 1] - CF[T - 25], gap=g[T - 1],
         mktvol=np.repeat(np.nanmedian(C2[T - 1] - C2[T - 73], 1)[:, None], n, 1), pq=P.pq[T - 1])
Y, HIT, FU = np.full((len(T), n), np.nan), np.zeros((len(T), n)), np.full((len(T), n), np.nan)
for i, t in enumerate(T):
    w = hit[t:t + HZ]
    first = np.where(w.any(0), w.argmax(0) + 1, HZ)
    e = t + first
    j = np.arange(n)
    Y[i] = ((P.so[e, j] - P.so[t]) - (P.po[e, j] - P.po[t])) / P.so[t]
    HIT[i] = w.any(0)
    FU[i] = (CF[e, j] - CF[t])
ok = liq[T] & np.isfinite(Y) & (np.abs(g[T - 1]) < .003)
odd = np.asarray(P.idx[T].quarter % 2 == 1)[:, None] & ok
print("base: hit rate %.2f%%, gap gain %.3f%%, funding %.3f%%, n %d" % (HIT[odd].mean() * 100, Y[odd].mean() * 100, FU[odd].mean() * 100, odd.sum()))
rows = []
for k, x in F.items():
    v = x[odd]
    q = pd.qcut(v, [0, .5, .8, .9, .95, .99, 1], duplicates="drop")
    z = pd.DataFrame(dict(q=q, hit=HIT[odd] * 100, gap=Y[odd] * 100, fund=FU[odd] * 100, win=((Y + FU)[odd] > .007) * 100)).groupby("q", observed=True).agg(n=("hit", "size"), hit=("hit", "mean"), gap=("gap", "mean"), fund=("fund", "mean"), win=("win", "mean")).round(3).reset_index()
    z.insert(0, "f", k)
    rows.append(z)
t = pd.concat(rows)
t["q"] = t.q.astype(str)
print(t.to_string(index=False))
