"""Daily book on the survivor-free panel. want[t] = columns to hold on session t. New names fill at the open of t (Yahoo) or the close of t (no open known); names leave at the close of their last wanted session.
Equal weight, at most `cap` a name, total `gross`; a held name is left alone unless it drifts over 50% from its target. Costs by size on real turnover; shorts pay borrow (array per name-day or by size); hedge in IWM."""
from base import *
FEE = {"c": (.0040, .0020, .0012, .0006)}   # a side: under $100m, 100-500m, 0.5-2bn, over 2bn (spread half plus impact plus commission)
def side_cost(mc): return np.select([mc >= 2e9, mc >= 5e8, mc >= 1e8], [.0006, .0012, .0020], .0040)
def borrow_flat(mc): return np.select([mc >= 2e9, mc >= 1e9, mc >= 3e8, mc >= 1e8], [.02, .04, .08, .20], .60)
def run(want, side=-1, cap=.05, gross=1., cost=1., borrow=1., hedge=1., fee=None, a0=None, a1=None, stop=None):
    a0 = a0 or next(t for t in range(T) if len(want[t])); a1 = a1 or T; w = np.zeros(N); ret = np.zeros(T); n = np.zeros(T, int); g = np.zeros(T); tn = np.zeros(T); bad = (END == 2) & (LAST < T - 1); hw = 0.; bc = 0.; ho = np.zeros(T); br = np.zeros(T)
    IW = B["IWM"]
    for t in range(a0, a1):
        W_ = want[t]; pnl = 0.; h = np.flatnonzero(w); mc = np.array(MC[t - 1]) if len(h) or len(W_) else None
        # exits decided at last close already done; carry the held names through t
        if len(h):
            r = np.array(R[t])[h].astype(float); r = np.where((SRC[h] == 0) & (np.abs(r) > 1.5), 0, r); r = np.clip(r, -.95, 3); gone = t > LAST[h]
            r = np.where(gone, 0, r); x = gone & bad[h] & (t == LAST[h] + 1); r = np.where(x, -.5 if side > 0 else 0., r); f = (fee[t, h] if fee is not None else borrow_flat(np.nan_to_num(mc[h]))) if side < 0 else 0
            pnl += side * (w[h] * r).sum(); b_ = (w[h] * f).sum() / 252 * borrow; pnl -= b_; br[t] = b_; w[h] *= 1 + r; w[h[gone]] = 0
        pnl += -side * hw * IW[t]
        keep = np.zeros(N, bool); W_ = np.asarray(W_, int); W_ = W_[(t <= LAST[W_])]; m = len(W_); tgt = min(cap, gross / max(m, 1))
        new = W_[w[W_] == 0]
        if len(new):   # fills at the open where there is one
            o = np.array(O[t])[new]; op = np.isfinite(o) & (o > .3) & (o < 3) & (SRC[new] == 1); pr = np.isfinite(np.array(P[t])[new]); q = new[op]; r = np.clip(1 / o[op] - 1, -.9, 3)
            f = side_cost(np.nan_to_num(mc[q])); pnl += side * (tgt * r).sum() - tgt * f.sum() * cost; tn[t] += tgt * len(q); w[q] = tgt * (1 + r); q = new[~op & pr]; f = side_cost(np.nan_to_num(mc[q])); pnl -= tgt * f.sum() * cost; tn[t] += tgt * len(q); w[q] = tgt
        # at the close: drop names not wanted tomorrow, trim drift
        nx = np.asarray(want[t + 1], int) if t + 1 < T else W_; keep[nx] = True; h = np.flatnonzero(w); out = h[~keep[h]]; pnl -= (w[out] * side_cost(np.nan_to_num(mc[out]))).sum() * cost if len(out) else 0; tn[t] += w[out].sum(); w[out] = 0
        h = np.flatnonzero(w); d = h[np.abs(w[h] - tgt) > .5 * tgt]
        if len(d): c = np.abs(w[d] - tgt); pnl -= (c * side_cost(np.nan_to_num(mc[d]))).sum() * cost; tn[t] += c.sum(); w[d] = tgt
        s = w.sum(); hn = hedge * s; pnl -= abs(hn - hw) * .0005 * cost; hw = hn; ret[t] = pnl; n[t] = (w > 0).sum(); g[t] = s
    return dict(ret=ret[a0:a1], t=np.arange(a0, a1), n=n[a0:a1], gross=g[a0:a1], turn=tn[a0:a1], borrow=br[a0:a1])
def wants(j, k, H, delay=0):
    """names wanted on sessions k+delay .. k+delay+H-1"""
    S = [set() for _ in range(T + 1)]
    for a, b in zip(j, k):
        for t in range(b + delay, min(b + delay + H, T)): S[t].add(a)
    return [np.fromiter(s, int, len(s)) for s in S]
def stats(r, t=None, lab=""):
    r = np.asarray(r); eq = np.cumprod(1 + r); n = len(r) / 252; dd = (1 - eq / np.maximum.accumulate(np.r_[1, eq])[1:]).max(); o = dict(cagr=100 * (eq[-1] ** (1 / n) - 1), sh=r.mean() / r.std() * np.sqrt(252), dd=100 * dd, vol=100 * r.std() * np.sqrt(252))
    by = {int(y): round(100 * (np.prod(1 + r[yr[t] == y]) - 1), 1) for y in np.unique(yr[t])} if t is not None else {}
    return f"{lab:26s} cagr {o['cagr']:6.1f} sh {o['sh']:5.2f} dd {o['dd']:5.1f} vol {o['vol']:5.1f} | " + " ".join(f"{str(y)[2:]}:{v:.0f}" for y, v in by.items()), o, by
