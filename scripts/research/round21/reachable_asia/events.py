"""New listings and the run-up to the ex-dividend day, dead names in, net of the quoted spread (SG) or half a tick (AU)."""
import numpy as np, pandas as pd, warnings
from feat import *
warnings.filterwarnings("ignore")
for m in ("sg", "au"):
    A = load(m); dt = pd.DatetimeIndex(A["dates"]); yr = np.asarray(dt.year); T = len(dt); dd, L = dead(A["c"]); C = ff(A["c"]); can = A["can"]; N = C.shape[1]; v = rmean(np.nan_to_num(A["val"]), 20); lx = np.nan_to_num(np.log(C[1:] / C[:-1])); U = (rmean(np.nan_to_num(A["val"]), 60) > 1e5) & (rmean(can.astype("float32"), 60) > .8); mk = np.zeros(T)
    for t in range(1, T): w = U[t - 1]; mk[t] = np.mean(np.expm1(lx[t - 1, w])) if w.sum() > 20 else 0
    I = np.cumsum(mk); f0 = np.isfinite(A["c"]).argmax(0)
    def ev(E, h, tag):
        E = [(t, j) for t, j in E if t + h < T and can[t, j]]; r = np.array([C[t + h, j] / C[t, j] * (1 - L[j] if 0 <= dd[j] < t + h else 1) - 1 - A["buy"][t, j] - A["sell"][min(t + h, dd[j]) if dd[j] >= 0 else t + h, j] for t, j in E]); x = r - np.array([I[t + h] - I[t] for t, _ in E]); y = yr[[t for t, _ in E]]; q = pd.Series(x).groupby(y).mean(); a = np.unique(y); k = np.array_split(a, 3)
        print(f"{m} {tag:44s} n {len(r):5d} net {100 * r.mean():6.1f}% median {100 * np.median(r):6.1f}% against the list {100 * x.mean():6.1f}% (t by year {q.mean() / q.std() * len(q)**.5:4.1f}) thirds", [round(100 * float(x[np.isin(y, z)].mean()), 1) for z in k])
    new = [j for j in range(N) if f0[j] > 250 and v[min(f0[j] + 20, T - 1), j] > 1e5]
    for d, h in ((5, 20), (5, 60), (20, 60), (20, 240), (240, 240)): ev([(f0[j] + d, j) for j in new if f0[j] + d < T], h, f"new listing, buy day {d}, hold {h}")
    new2 = [j for j in new if f0[j] + 20 < T and C[f0[j] + 20, j] > 1.2 * C[f0[j], j]]; ev([(f0[j] + 21, j) for j in new2 if f0[j] + 21 < T], 120, "new listing up 20% in 20 days, hold 120")
    if m == "sg":
        cd, xd = A["cd"], A["xd"]; E = [(t + 1, j) for j in range(N) for t in np.where(cd[1:, j] & ~cd[:-1, j])[0] + 1 if t + 1 < T and v[t, j] > 1e5]; [ev(E, h, f"dividend declared, hold {h}") for h in (5, 20, 60)]
        X = [(t, j) for j in range(N) for t in np.where(xd[:, j])[0] if t > 25 and v[t, j] > 1e5]; ev([(t - 11, j) for t, j in X], 10, "10 sessions before the ex-day to the day before"); ev([(t - 1, j) for t, j in X], 1, "over the ex-day itself"); ev([(t, j) for t, j in X], 20, "from the ex-day, hold 20")
open(D / "trials_count.txt", "a").write("events 18\nchecks alive luck delay size 40\n")
