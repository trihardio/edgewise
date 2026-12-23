"""Version grids of the single books, each run alone from 2006 (nets from 2010): the raw material of the yearly choice. Daily returns to data/g_<book>_<k>.parquet."""
from lib import *; import itertools, time
np.seterr(all="ignore"); t0 = time.time(); X = pd.Series(m("X")); C, br = m("C"), m("br")
UP = (m("ma50") > m("ma200")) & (C > m("ma50")) & m("U") & (m("hi") >= .95); r5 = m("r5") < .2; rsm = m("rsm"); cols = np.array(COLS)
GT = {"none": np.ones(T, bool), "br3": br > .3, "br4": br > .4, "br5": br > .5, "x50": (X > X.rolling(50).mean()).to_numpy(), "bull": ((X > X.rolling(200).mean()) & (X.rolling(50).mean() > X.rolling(200).mean())).to_numpy()}
LG = list(itertools.product((.85, .9, .95), GT, (5, 7, 10, 15), ("any", "nc"), (3., 5.), (2.5, 3., 4.)))
def Lv(v): q, g, K, nc, st_, tm = v; s = UP & (rsm >= q) & GT[g][:, None]; s = s & r5 if nc == "nc" else s; return sleeve(np.where(s, rsm, np.nan).astype("float32"), exitf(tm), K, 1., st_)
NG = list(itertools.product(("netsm", "neta", "netm"), (3, 5, 8, 10, 15), (2., 4.), ("none", "br4")))
def Nv(v): s, K, kp, g = v; return neural(s, K, kp, -1. if g == "none" else .4)
TG = list(itertools.product(("mom", "calm", "sum"), (7, 10, 15), (0, 1, 2, 3), (0, 1)))
def Tv(v): r, K, x, vs = v; return trend(r, K, x, bool(vs))
name = lambda v: "|".join(map(str, v))
if __name__ == "__main__":
    for bk, G, f, a in (("L", LG, Lv, "2006-06-01"), ("N", NG, Nv, "2010-01-01"), ("T", TG, Tv, "2006-06-01")):
        for tag, kw in (("1", {}), ("2", dict(k=2.)), ("b", dict(cap=1e9))):
            R = pd.DataFrame({name(v): run([f(v)], start=a, **kw).astype("float32") for v in G}); R.to_parquet(ME / f"data/g_{bk}_{tag}.parquet"); z = R["2011":]; q = pd.DataFrame([st(z[c].astype(float)) for c in z]); print(bk, tag, len(G), "versions; 2011-26 median", q.median().round(2).to_dict(), "5-95% cagr", q.cagr.quantile([.05, .95]).tolist(), f"{time.time() - t0:.0f}s", flush=True)
