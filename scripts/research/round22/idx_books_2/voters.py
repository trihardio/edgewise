"""What the 60 voters of the Vote Book will hold after the next open (row t is known at the close of t), for any clock of the neural voters. Same rules as intent.py, as functions."""
from eng import *
NV = list(itertools.product((0, 1), (3, 5, 8, 10, 15), (2, 4), (0, 2)))
def pick(s, X, top, lo):
    q = lambda Y: np.searchsorted(s.yr, Y); return {Y: np.argsort(-(X[:, lo:q(Y)].mean(1) / (X[:, lo:q(Y)].std(1) + 1e-12)), kind="stable")[:top] for Y in range(2010, 2028) if q(Y) - lo > 100}
def weights(s, run, P_):
    I = np.zeros((s.T, s.N))
    for i in sorted(set(np.concatenate(list(P_.values())))): run(i, W=np.zeros((s.T, s.N)), WI=I, on=np.isin(s.yr, [Y for Y in P_ if i in P_[Y]]))
    for Y, q in P_.items(): I[s.yr == Y] /= len(q)
    return I.astype("float32")
def leaders_leg(s, cx=1.):
    cand = order(np.array(s.a["smp"]), np.array(s.g("lead")) if s.alt is None else s.alt["lead"], 60); RL = np.stack([s.leaders(v, cand, a="2006-06-01", cx=cx)["ret"].to_numpy() for v in LV])
    P_ = pick(s, RL, 40, s.at("2006-06-01")); return weights(s, lambda i, **k: s.leaders(LV[i], cand, a="2009-12-01", cx=cx, sized=1, **k), P_), P_
def neural_leg(s, every=5, phases=None, cx=1.):
    f = lambda k: np.array(s.g(k)) if s.alt is None else s.alt[k]; pool, smp = f("pool"), np.array(s.a["smp"]); n = np.where(pool, f("net"), np.nan); SC = [n, .75 * n + .25 * smp]; RK = [ranks(x, np.isfinite(x)) for x in SC]; TP = [order(x, pool, 15) for x in SC]; I = []
    for ph in range(every) if phases is None else phases:
        def rn(i, sized=0, **k): j, K, mu, g = NV[i]; return s.weekly(RK[j], TP[j][:, :K], K, mu * K, gate=g, off=ph, cx=cx, sized=sized, every=every, **k)["ret"].to_numpy()
        P_ = pick(s, np.stack([rn(i) for i in range(40)]), 20, s.at("2010-01-01")); P_.setdefault(2010, np.arange(40)); I.append(weights(s, lambda i, **k: rn(i, 1, **k), P_))
    return sum(I) / len(I)
def target(L, N_, fl=.015, x=1.25): W = .5 * L.astype("float64") + .5 * N_; W = np.where(W < fl, 0, W); return W * np.minimum(x, 1 / np.maximum(W.sum(1), .01))[:, None]
def scrambled(which, cut):
    """The same table with every number after the cut replaced by that of another random day and stock: nothing before the cut may move."""
    s = D(which); c = s.at(cut); rng = np.random.default_rng(0); t = c + rng.permutation(s.T - c); j = rng.permutation(s.N)
    def mix(v): v = np.array(v); v[c:] = v[t][:, j] if v.ndim == 2 else v[t]; return v
    s.a = {k: mix(v) for k, v in s.a.items()}; s.br = mix(s.br); g = np.array(s.gate).T.copy() if s.gate.shape[0] < 20 else np.array(s.gate); g[c:] = g[t]; s.gate = arr(g.T, "uint8"); s.alt = {k: mix(s.g(k)) for k in ("lead", "pool", "net")}
    s.m = M(**{k: v.ctypes.data for k, v in s.a.items()}, br=s.br.ctypes.data, N=s.N); return s, c
D.alt = None
