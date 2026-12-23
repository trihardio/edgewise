"""IDX, all eight vote panels averaged by rank: does picking by votes beat picking the same way at random? Always in, and in only when breadth is up (in above 50%, out below 35%)."""
import sys; sys.argv = [sys.argv[0], "4idx_150", "2010"]
from idxbook import *
P = Panel("idx", end="2026-12-22", R=10, seed=99); br = np.load(P.D / "br.npy")[:P.T]; Z = 0
for f in sorted((ME / "data").glob("vote_*idx*.npy")): V = np.load(f)[:P.T]; V = np.where(P.u.T | (V != 0), V, np.nan); Z = Z + pd.DataFrame(V).rank(axis=1, pct=True).to_numpy(np.float32)
del V; gate = np.zeros(P.T, bool); on = False
for t in range(P.T): on = br[t] > .5 if not on else br[t] > .35; gate[t] = on
r_ = lambda x: dict(all=stat(x["2010":], 245)["cagr"], late=stat(x["2021":], 245)["cagr"], sr=stat(x["2010":], 245)["sr"])  # noqa: E731
for nm, gt in (("always", None), ("hysteresis gate", gate)):
    for Nn, X in ((10, 4), (20, 4)):
        x, tu = hold(P, np.nan_to_num(Z, nan=-9), Nn, X, gt); log("idx all", f"votes, winners kept on limit-up days, {nm} N{Nn} turn{tu['2010':].mean():.3f}", x, "2010-01-01", 245); real = r_(x); rnd = []
        for r in range(8):
            Q = np.full_like(Z, -9.); bl = np.arange(P.T) // 91
            for t in range(P.T): pm = P.perm[r, bl[t]]; j = np.nonzero(P.u[:, t])[0]; m = pm[j]; ok = m >= 0; Q[t, j[ok]] = np.nan_to_num(Z[t, m[ok]], nan=0)
            rnd.append(r_(hold(P, Q, Nn, X, gt)[0]))
        print("   votes", {k: round(float(v), 2) for k, v in real.items()}, "random mean", {k: round(float(np.mean([a[k] for a in rnd])), 2) for k in real}, "random best", {k: round(float(np.max([a[k] for a in rnd])), 2) for k in real}, flush=True)
