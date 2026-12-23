"""First scan: own residual move, peers' move, own minus peers, and leaders (bigger peers) only, on an 8-hour grid."""
from grid import *
import warnings; warnings.filterwarnings("ignore")
import os
G = Grid(int(os.environ.get("S", 8)), 100); e = L("e"); z = np.load(D/"peers.npz"); I, R = z["I"], np.clip(z["R"], 0, None); wk = np.minimum(G.d//7, I.shape[0]-1)
dq = pd.DataFrame(L("dqv").T).rolling(14, min_periods=5).median().shift(1).to_numpy().T
def peer(x, n=10, lead=None):
    """Correlation-weighted mean of x over each coin's peers; lead=True only peers trading more than the coin, False only smaller ones."""
    o = np.full(x.shape, np.nan, np.float32)
    for j in np.unique(wk):
        t = wk == j; ids = I[j, :, :n]; w = R[j, :, :n]*(ids >= 0); a = np.flatnonzero(ids[:, 0] >= 0)
        if not len(a): continue
        w = w[a]; q = dq[:, j*7]
        if lead is not None: b = q[ids[a]] > 1.5*q[a][:, None]; w = w*(b if lead else ~b)
        xx = x[:, t][ids[a]]; ok = np.isfinite(xx); ww = w[:, :, None]*ok; s = ww.sum(1); o[np.ix_(a, t)] = np.where(s > .15, (ww*np.nan_to_num(xx)).sum(1)/np.maximum(s, 1e-9), np.nan)
    return o
if __name__ == "__main__":
    for k in (1, 4, 8, 24, 72, 168):
        x = G.at(rsum(e, k)); p = peer(x); ld = peer(x, 15, True); sm = peer(x, 15, False); q = G.sig*np.sqrt(k)
        for nm, s in (("own", x/q), ("peer", p/q), ("gap peer-own", (p-x)/q), ("leaders", ld/q), ("leaders-own", (ld-x)/q), ("small peers", sm/q)):
            show(G, "scan1nomeme", f"{nm} {k}h", G.ls(s, 15), pr=False)
