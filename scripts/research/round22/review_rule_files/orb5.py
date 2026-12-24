"""Does the opening-range trigger add anything? 20 accounts of the rule against 20 of random 10:00 or 11:00 bars in the same strong-stock state, all with the Rp 1bn floor."""
import numpy as np, pandas as pd
from orb2_go import *
N = 20; fl = {n: pd.DataFrame(np.nan_to_num(A[n]["V"] * A[n]["C"] * A[n]["rawk"])).rolling(140, min_periods=70).mean().to_numpy() * 7 >= 1e9 for n in ST}; out = {}
for n in ST:
    s, p = S[n] & fl[n], signals(A[n], orb=False) & fl[n]; T = pd.DatetimeIndex(A[n]["T"]).normalize(); cnt = pd.Series(s.sum(1)).groupby(T).sum(); cnt = cnt[cnt > 0]; print(n, "trigger bars", int(s.sum()), "state bars at 10:00 and 11:00", int(p.sum()), "days", len(cnt), pd.Series(p.any(1)).groupby(T).any().sum())
    def same(r):
        o = np.zeros_like(p)
        for d, c in cnt.items(): i, j = np.nonzero(p & (T == d)[:, None]); q = r.choice(len(i), min(int(c), len(i)), False); o[i[q], j[q]] = True
        return o
    def anyday(r): i, j = np.nonzero(p); q = r.choice(len(i), int(s.sum()), False); o = np.zeros_like(p); o[i[q], j[q]] = True; return o
    for nm, f in (("rule", lambda r: s), ("random, same days", same), ("random, any day of the state", anyday)):
        g, R = [], []
        for i in range(N): log = []; x = run(A[n], f(np.random.default_rng(1000 + i)), seed=i, start=ST[n], log=log, const=True); g.append(x); R.append(np.mean([q[5] for q in log]))
        out[n, nm] = g; c = [100 * ((1 + x).prod() ** (242 / len(x)) - 1) for x in g]; print(f"  {nm:30s} a year median {np.median(c):5.1f} (10-90%: {np.quantile(c, .1):.1f} to {np.quantile(c, .9):.1f}) sharpe {np.median([x.mean() / x.std() * 242 ** .5 for x in g]):.2f} R {np.mean(R):+.2f}", flush=True)
for nm in ("rule", "random, same days", "random, any day of the state"):
    c = [100 * (((1 + out["old", nm][i]).prod() * (1 + out["new", nm][i]).prod()) ** (242 / (len(out["old", nm][i]) + len(out["new", nm][i]))) - 1) for i in range(N)]; print("joined", nm, round(float(np.median(c)), 1), "share of random accounts above the rule's median", "" if nm == "rule" else round(float(np.mean(np.array(c) > base)), 2)); base = np.median(c) if nm == "rule" else base
