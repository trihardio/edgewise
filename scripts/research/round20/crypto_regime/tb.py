"""Thrust book, step 1: every hour whose market move is 2+ normal hours UP -> coins, hourly open paths for 121 h, funding, facts. data/tb.npz"""
from hr import *
M = market(); U = uni80(); o, c, fu, qv = (C.L(f, "r") for f in ("open", "close", "fund", "qv")); H = 121
mk = M.mk; z = (mk / mk.rolling(720, min_periods=400).std().shift(1)).to_numpy(); up = M.up.to_numpy()
q = np.flatnonzero((z >= 2) & (M.n.to_numpy() >= 20) & (np.arange(C.T) > 24 * 45)); print(len(q), "hours")
P = np.full((len(q), 80, H + 1), np.nan, np.float32); FN = np.zeros((len(q), 80, H + 1), np.float32); I = np.full((len(q), 80), -1, np.int16); A = np.full((len(q), 80, 4), np.nan, np.float32)
B = np.full((len(q), H + 1), np.nan, np.float32)
def cut(a, t): x = a[t + 1:t + 2 + H]; r = np.full(H + 1, np.nan, np.float32); r[:len(x)] = x; return r
for i in range(C.N):                                                  # coin by coin: one row in memory
    d = np.flatnonzero(U[i, q // 24]);
    if not len(d): continue
    oi, ci, fi, qi = (np.asarray(a[i]) for a in (o, c, fu, qv)); last = np.flatnonzero(np.isfinite(ci))[-1]
    for e in d:
        t = q[e]; j = int((I[e] >= 0).sum()); I[e, j] = i; p = cut(oi, t)
        if last < t + 1 + H and last >= t + 1: p[last - t:] = ci[last]      # a coin that dies leaves at its last close
        P[e, j] = p; f = cut(fi, t); FN[e, j] = np.nan_to_num(f); w = ci[t - 720:t + 1]
        A[e, j] = ci[t] / ci[t - 1] - 1, np.nansum(qi[t - 168:t]), np.nansum(fi[t - 71:t + 1]), ci[t - 1] / ci[t - 169] - 1 if t > 169 else np.nan
ob = np.asarray(o[C.BTC]); cb = np.asarray(c[C.BTC])
for e, t in enumerate(q): B[e] = cut(ob, t)
ix = (1 + mk.clip(-.3, .3)).cumprod(); G = np.c_[[(ix / ix.shift(1).rolling(24 * n, min_periods=24 * n // 2).mean() - 1).to_numpy()[q] for n in (10, 30)]].T
bs = pd.Series(cb); G = np.c_[G, (bs / bs.rolling(24 * 50, min_periods=600).mean() - 1).to_numpy()[q], up[q], z[q]]
np.savez(D / "tb.npz", q=q, P=P, FN=FN, I=I, A=A, B=B, G=G); print(P.nbytes / 1e6, "MB", pd.Series(C.idx[q].year).value_counts().sort_index().to_dict())
