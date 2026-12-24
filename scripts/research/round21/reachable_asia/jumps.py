"""Data faults inside the held books: every day a held name moved more than 40%, and the ten best trades.  jumps.py <mkt> <min> <kind> <gate|always> <step>; then the book without any such day's gain"""
import sys, numpy as np, pandas as pd, warnings
from feat import *; from learn import scores, picks
from book import book, stats
warnings.filterwarnings("ignore"); m, mn, kind, gt, step, a0 = sys.argv[1], float(sys.argv[2]), sys.argv[3], sys.argv[4], int(sys.argv[5]), int(sys.argv[6]); Y0 = {"sg": 2001, "hk": 2010, "my": 2005}[m]
A = load(m); dt = pd.DatetimeIndex(A["dates"]); T = len(dt); dd, L = dead(A["c"]); C = ff(A["c"]); can = A["can"]; s0 = np.searchsorted(dt, pd.Timestamp(f"{Y0}-01-01")); yr = np.asarray(dt.year); days = np.arange(260, T - 2, step); F = facts(A, days, m); R = forward(A, days, dd, L); y = yr[days]; ok = (F["traded60"] > .85) & (F["value"] > mn) & can[days] & (A["raw"][days] >= {"sg": .05, "hk": 0, "my": .1}[m])
if "known" in A: ok &= A["known"][days]
lr = np.zeros(T)
for i in range(len(days)): w = ok[i]; a = days[i] + 1; b = days[i + 1] + 1 if i + 1 < len(days) else T - 1; p = C[a:b + 1, w] / C[a, w]; e = np.nanmean(p, 1); lr[a + 1:b + 1] = np.nan_to_num(e[1:] / e[:-1] - 1)
ix = np.cumprod(1 + lr); g = ix > pd.Series(ix).rolling(200, 1).mean().to_numpy(); S, _ = scores(F, np.where(ok, R, np.nan), ok & np.isfinite(R), y, Y0, kind); P = picks(np.where(ok, S, np.nan), days, 20, 2.5, g if gt == "gate" else None); r, tn, tl = book(C, can, A["buy"], A["sell"], P, dd, L, s0); raw, V = A["raw"], np.nan_to_num(A["val"]); hit = []
for a, b, j, q in tl:
    d = C[a + 1:b + 1, j] / C[a:b, j] - 1
    for k in np.where(np.abs(d) > .4)[0]: t = a + 1 + k; hit.append((dt[t].date(), A["codes"][j], round(float(d[k]), 2), raw[t - 1:t + 2, j].round(2).tolist(), round(float(V[t, j] / (V[max(0, t - 40):t, j].mean() + 1)), 1)))
hit = sorted(set((h[0], h[1], h[2], str(h[3]), h[4]) for h in hit), key=lambda h: -abs(h[2])); print(m, "days over 40% while held", len(hit)); [print("  ", *h) for h in hit[:14]]
print("best trades"); [print("  ", A["codes"][j], dt[a].date(), dt[b].date(), round(100 * q), "%  biggest day", round(100 * float(np.nanmax(C[a + 1:b + 1, j] / C[a:b, j] - 1)))) for a, b, j, q in sorted(tl, key=lambda x: -x[3])[:8]]
C2 = C.copy(); lx = np.zeros_like(C); lx[1:] = C[1:] / C[:-1] - 1; big = lx > .4; f = np.where(big, 1 + lx, 1); C2 = C / np.cumprod(f, 0); r2, _, _ = book(C2, can, A["buy"], A["sell"], P, dd, L, s0); u = yr >= a0; print("book", {k: round(float(v), 2) for k, v in stats(r[u]).items()}, "every gain over 40% in a day set to zero", {k: round(float(v), 2) for k, v in stats(r2[u]).items()})
