"""Fast monthly book for a ranking: hold the best N, trade every q months, keep a holding while it stays in the best buf x N. Costs: measured half-spread + 0.05% a side."""
from ml import *; import sim
b = np.load(D / "base.npz"); tt = b["t"]; M = len(tt); hs = sim._hs(); d = load(); X, mi, jj = d["X"], d["mi"].astype(int), d["j"]; J = np.unique(jj); pos = np.full(N, -1); pos[J] = np.arange(len(J)); ci = pos[jj]
dense = lambda v: (lambda o: (o.__setitem__((mi, ci), v), o)[1])(np.full((M, len(J)), np.nan, "f4"))
FW = np.clip(b["fwd"][:, J], -1, 10); HSJ = hs[:, J]; MCJ = b["mc"][:, J]; PXJ = b["p"][:, J]; DVJ = b["dv"][:, J]; ALIVE = np.isfinite(FW); FW0 = np.nan_to_num(FW)
def mret(r):
    """a daily series compounded over the same windows as FW: close t+1 to close of next month's t+1"""
    C = np.r_[0, np.cumsum(np.log1p(r))]; a = np.minimum(tt + 2, T); e = np.r_[a[1:], T]; return np.exp(C[e] - C[a]) - 1
SPY, IWM = mret(etf("SPY")), mret(etf("IWM"))
def band(lo, hi=1e15, pmin=3): return (MCJ >= lo) & (MCJ < hi) & (PXJ >= pmin)
def msim(P, U, n, q=3, buf=1.0, cost=1.0, y0=2014, sign=1, comm=.0005, off=0, wt=None, fee=None):
    """monthly net returns of the band's best n (sign=-1: a short of the worst n), equal weight, drifting between trades"""
    m0 = int(np.flatnonzero(yr[tt] >= y0)[0]) - 1; w = np.zeros(P.shape[1]); R, TO, NN = np.zeros(M), np.zeros(M), np.zeros(M); Q = np.where(U & np.isfinite(P), sign * P, -np.inf)
    for m in range(m0, M - 1):
        c = 0.
        if (m - m0 - off) % q == 0 or m == m0:
            k = np.isfinite(Q[m]); r = np.full(len(w), 1e9); o = np.argsort(-Q[m], kind="stable")[:k.sum()]; r[o] = np.arange(len(o)); hold = (w != 0) & (r < n * buf); f = n - hold.sum(); new = [x for x in o[: int(n * buf) + n] if not hold[x]][: max(f, 0)]; g = hold.copy(); g[new] = True
            t = np.where(g, 1. if wt is None else np.nan_to_num(wt[m]), 0.); t = t / t.sum() if t.sum() > 0 else t; tr = np.abs(t - w); c = (tr * (comm + np.nan_to_num(HSJ[m], nan=.03))).sum() * cost; TO[m] = tr.sum(); w = t; NN[m] = g.sum()
        r_ = (w * FW0[m]).sum(); fe = (w * np.nan_to_num(fee[m])).sum() / 12 if fee is not None else 0.; R[m] = sign * r_ - c - fe; w = w * (1 + FW0[m]) / (1 + r_) if w.sum() > 0 and r_ > -1 else w; w = np.where(ALIVE[min(m + 1, M - 1)], w, 0.)       # the money of a dead name waits for the next trade
    return R, TO, m0
def st(R, m0, bench=SPY):
    r = R[m0:M - 1]; e = np.cumprod(1 + r); s = bench[m0:M - 1]; Yy = yr[np.minimum(tt[m0:M - 1] + 2, T - 1)]; cv = np.cov(r, s); be = cv[0, 1] / cv[1, 1]; al = r.mean() - be * s.mean(); res = r - be * s - al
    return dict(cagr=(e[-1] ** (12 / len(r)) - 1) * 100, sh=r.mean() / r.std() * 12 ** .5, dd=(1 - e / np.maximum.accumulate(np.r_[1, e])[1:]).max() * 100, beta=be, alpha=al * 1200, at=al / res.std() * len(r) ** .5, yr={int(y): round((np.prod(1 + r[Yy == y]) - 1) * 100) for y in np.unique(Yy)})
def pr(nm, R, m0, TO=None, bench=SPY): s = st(R, m0, bench); print(f"{nm:30s} {s['cagr']:6.1f}% sh {s['sh']:5.2f} dd {s['dd']:3.0f} beta {s['beta']:5.2f} alpha {s['alpha']:5.1f} t {s['at']:4.1f}" + (f" to {TO.sum() / (len(TO) - m0) * 12:4.1f}" if TO is not None else "") + " | " + " ".join(str(v) for v in s["yr"].values()), flush=True); return s
