"""Every kind of calendar event x moment x holding time x side as one book (0.1 of equity a trade, at most 1x together, size fixed at entry), then the yearly rolling choice."""
import itertools, heapq; from cc import *
MULT = float(sys.argv[2]) if len(sys.argv) > 2 else 1.; HS = (24, 72, 168); WT = .1; HC = .0014
z = pd.read_parquet(D / "calx.parquet"); z = z[z.kind != "until"]; fst = np.array([hour(t) for t in C.first_traded_bar])
def events(z):
    """anchor -> table (cat, i, h, H list). post: first full hour after the post; day0: 00:00 of the day; end: 24:00 of the last day; pre: from the post, at most 72 h before day0, until day0"""
    a = z[z.lead >= 1]; pre = z[(z.lead >= 24) & (z.lead < 24 * 60)].copy(); pre["h"] = np.maximum(pre.pubh, pre.d0h - 72); pre["H"] = pre.d0h - pre.h
    return dict(post=z.assign(h=z.pubh, H=0), day0=a.assign(h=a.d0h, H=0), end=a.assign(h=a.d1h + 24, H=0), pre=pre)
_g = {}
def gross(i, h, H):
    """daily profit of a short, fees apart: (first day, array, coin fee at entry, coin fee at exit)"""
    k = (i, h, H)
    if k not in _g:
        g = trade(i, h, H, -1, "majors", 0.)
        if g is None or len(g) < H: _g[k] = None
        else: d = h // 24; q = np.zeros((h % 24 + len(g) + 23) // 24 * 24); q[h % 24:h % 24 + len(g)] = g; _g[k] = (d, q.reshape(-1, 24).sum(1).astype(np.float32))
    return _g[k]
def bk(e, H, side, w=WT, mult=1., T=None):
    x = np.zeros(ND + 12); op_ = []; tot = 0.; last = {}
    for i, h, H1 in zip(e.i.values, e.h.values, e.H.values):
        H_ = H or H1
        if h < 200 or h + H_ > NH - 30: continue
        while op_ and op_[0][0] <= h: tot -= heapq.heappop(op_)[1]
        if last.get(i, -1) > h: continue      # one position a coin
        k = min(w, 1. - tot)
        if k < .02: continue
        g = gross(int(i), int(h), int(H_))
        if g is None: continue
        d, q = g; c = COST[int(i)] * mult; x[d:d + len(q)] -= side * k * q; x[d] -= k * (c + HC / 2 * mult); x[d + len(q) - 1] -= k * (c + HC / 2 * mult); heapq.heappush(op_, (h + H_, k)); tot += k; last[i] = h + H_
        if T is not None: T.append((h, -side * q.sum() - 2 * c - HC * mult, i))
    return x[:ND]
def allv(z, mult=1., cats=None):
    E = events(z); A, N, TT = [], [], []
    for a, e in E.items():
        e = e.sort_values("h").drop_duplicates(["cat", "i", "h"])
        for c, g in e.groupby("cat"):
            if len(g) < 60: continue
            for H in (HS if a != "pre" else (0,)):
                for s in (1, -1): T = []; A.append(bk(g, H, s, mult=mult, T=T)); N.append((c, a, H, s)); TT.append(np.array(T))
    return np.array(A), N, TT
if __name__ == "__main__":
    A, N, TT = allv(z, MULT); np.savez_compressed(D / f"cal2_{MULT:g}.npz", A=A.astype(np.float32), N=np.array([f"{c}|{a}|{H}|{s}" for c, a, H, s in N])); print("versions", len(N))
    y0 = int(sys.argv[1]) if len(sys.argv) > 1 else 2023; a0 = np.flatnonzero(np.abs(A).sum(0) > 0)[0]; sh = A[:, a0:].mean(1) / A[:, a0:].std(1) * 365 ** .5; o = np.argsort(-sh); print("share positive", (sh > 0).mean().round(2), "median Sharpe", np.median(sh).round(2))
    for k in o[:22]: t = TT[k]; d = pd.Series(t[:, 1]).groupby(t[:, 0] // 24).mean(); print(f"{str(N[k]):36s} Sh {sh[k]:+.2f} n {len(t)} d {len(d)} net {100*t[:,1].mean():+.2f}% t {d.mean()/d.std()*len(d)**.5:+.1f}", yrs(A[k], YR))
    for K in (1, 3, 5, 10, 20): r, pk = roll(A, y0, K, a0); print("ROLL", K, st(r), yrs(r, YR[YR >= y0]), [N[j] for j in pk[2026][:3]])
