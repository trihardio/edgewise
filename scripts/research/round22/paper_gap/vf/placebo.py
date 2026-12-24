"""Averaged Venue Fade: the same coins shorted on other days.  Each event moved by 40 to 400 days (same coin, same filters), 200 times."""
import time, numpy as np, pandas as pd
import veto as X
from veto import *
F = X.all_events(); rng = np.random.default_rng(9); t0 = time.time()
def avg(E):
    X.LEG.clear(); return pd.DataFrame({g: X.book2(E, g[1], g[2], g[3], g[4], g[0])[0] for g in GRID})["2022":].mean(axis=1)
real = st(avg(F)); print("real", real, round(time.time() - t0)); z = []
while len(z) < 200 and time.time() - t0 < 1500:
    r = []
    for e in F.itertuples():
        for _ in range(8):
            i = int(e.i) + 24 * int(rng.integers(40, 401)) * (1 if rng.random() < .5 else -1); j = int(e.j)
            if i < 100 or i >= N - 24 or i - first[j] < 504 or not np.isfinite(op[i, j]): continue
            w = np.nansum(np.asarray(qv[i-72:i, j]))
            if w < 3e6: continue
            r.append((i, e.ven, e.sym, j, float(cl[i-1, j] / op[i-72, j] - 1), w, 0., 0.)); break
    q = st(avg(pd.DataFrame(r, columns=F.columns).sort_values(["i", "qv"], ascending=[True, False]).reset_index(drop=True))); z.append((q["cagr"], q["sh"], len(r)))
z = pd.DataFrame(z, columns=["cagr", "sh", "n"]); print(len(z), "runs, events kept", int(z.n.mean()), "of", len(F)); print("return a year 5/50/95%", z.cagr.quantile([.05, .5, .95]).round(1).tolist(), "best", z.cagr.max(), "| Sharpe", z.sh.quantile([.05, .5, .95]).round(2).tolist(), "best", z.sh.max(), "| as good as the real one:", int((z.sh >= real["sh"]).sum()), "of", len(z))
