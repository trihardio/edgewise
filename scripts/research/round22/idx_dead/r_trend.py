"""Trend State and Rescue on one table: the reviewer's 144 versions and January choice of five, then the same picks with holdings that stop trading for 60 sessions written down by 50, 90 and 100%. r_trend.py old|new"""
import sys, pathlib, time; v = sys.argv[1]; D0 = pathlib.Path("scripts/research/round22/idx_dead/data").resolve(); sys.dont_write_bytecode = True; O = D0 / "out"; O.mkdir(exist_ok=True)
sys.path.insert(0, str(D0 / f"mirror/{v}/scripts/research/round19/review_rescue_stocks"))
import numpy as np, pandas as pd; from book import *; from stress import fixed, key
def idle_out(D, n=60):
    """listed, but False through every stretch of n or more sessions without a trade: the C code then writes the holding down as the stretch begins"""
    L = D["listed"].copy().astype(bool); tr = D["tr"].astype(bool)
    for j in range(tr.shape[1]):
        t = np.flatnonzero(tr[:, j]); 
        if not len(t): continue
        t = np.r_[t, tr.shape[0]]
        for i in np.flatnonzero(np.diff(t) > n): L[t[i] + 1:t[i + 1], j] = False
    return L
if __name__ == "__main__":
    D = load("splice"); days = pd.DatetimeIndex(D["days"]); names = D["names"]; out = {}; pr = lambda x: pd.DataFrame(x).rank(axis=1, pct=True).to_numpy(np.float32); L1 = idle_out(D)
    for b in ("trend", "rescue"):
        F = features(D) if b == "trend" else features(D, state=False, breadth=0)
        if b == "rescue":
            fire = np.load(ME / "data/sig.npz")["S"].any(0); liq = F["cand"].copy(); q = {k: np.where(fire & liq, F[k], np.nan).astype(np.float32) for k in ("mom", "calm")}; q["sum"] = pr(q["mom"]) + pr(q["calm"]); F.update(q); F["cand"] = fire & liq
        t0 = time.time(); R = grid(D, F); R.columns = [c if isinstance(c, str) else "|".join(map(str, c)) for c in R.columns]; R.to_parquet(ME / f"data/grid_{'splice' if b == 'trend' else 'rescue'}.parquet"); x, P = chain(R); print(v, b, "grid", round(time.time() - t0), "s"); stats(x, f"{v} {b} as reviewed"); out[f"{b}|none"] = x
        E = {**D, "listed": L1}
        for wd in (.5, .9, 1.): z = fixed(E, F, P, dead=wd); stats(z, f"{v} {b} idle 60, -{wd:.0%}"); out[f"{b}|{wd}"] = z
        z = fixed(D, F, P, cm=2.); stats(z, f"{v} {b} 2x costs"); out[f"{b}|2x"] = z
        t1 = days.searchsorted(pd.Timestamp("2003-01-01")); dead = {}                                    # holdings of the picked versions that ended in a write-down
        for Y, p in P.items():
            for u in p:
                for i, a, e, r, pnl in run(E, F, key(u), t1, dead=1.)[2]:
                    if r <= -.999 and days[int(e)].year == Y: dead.setdefault((names[int(i)], str(days[int(e)].date())), []).append(u)
        print(v, b, "holdings written down in the chain:", {k: len(w) for k, w in sorted(dead.items(), key=lambda q: q[0][1])}, flush=True)
    pd.DataFrame(out).to_parquet(O / f"T_{v}.parquet")
