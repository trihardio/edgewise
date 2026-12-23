"""Thrust book, step 2: one version -> daily returns at 1x. Cost on every change of weight: coin's fee plus slippage (0.15% alts), bitcoin 0.07%."""
import warnings; warnings.filterwarnings("ignore")
from hr import *
Z = np.load(D / "tb.npz"); q, P, FN, I, A, B, G = (Z[k] for k in ("q", "P", "FN", "I", "A", "B", "G")); CO = C.COST.astype(float)
ND = C.T // 24; DAY = C.idx[::24].tz_localize(None).normalize(); rk = lambda x: pd.DataFrame(x).rank(axis=1, pct=True).to_numpy()
ok = np.isfinite(P[:, :, 0]) & (I >= 0) & np.isfinite(A[:, :, 0]); R1, R2 = rk(np.where(ok, A[:, :, 0], np.nan)), rk(np.where(ok, -A[:, :, 1], np.nan)); RC = rk(R1 + R2)
Pf = pd.DataFrame(P.reshape(-1, P.shape[2])).ffill(axis=1).to_numpy().reshape(P.shape)                     # no bar: last price
X = Pf / Pf[:, :, :1] - 1 - np.cumsum(np.where(np.arange(P.shape[2]) == 0, 0, FN), 2); XB = pd.DataFrame(B).ffill(axis=1).to_numpy(); XB = XB / XB[:, :1] - 1; del P, FN, Z
SEL = dict(all=ok, hour5=ok & (R1 > .8), combo=ok & (RC > .8), third=ok & (R1 > 2 / 3)); FIL = dict(none=np.ones(len(q), bool), ix10=G[:, 0] > 0, ix30=G[:, 1] > 0, btc50=G[:, 2] > 0)
def sim(k, H, sel, hedge, fil, cost=1., lag_mask=None, trades=False):
    E = np.flatnonzero((G[:, 4] >= k) & FIL[fil] if lag_mask is None else lag_mask); eq = np.ones(C.T + 200); cur = np.zeros(C.N + 1); lvl, t_end, out = 1., -1, []
    c = np.r_[CO, .0007] * cost; S = SEL[sel]
    for n, e in enumerate(E):
        t = q[e] + 1; s = S[e]
        if s.sum() < 4 or t >= C.T: continue
        if t > t_end: cur[:] = 0                                                                            # the old basket was sold at its own end
        w = np.zeros(C.N + 1); w[I[e, s]] = 1 / s.sum(); w[-1] = -hedge; fee = (np.abs(w - cur) * c).sum()
        nx = q[E[n + 1]] + 1 if n + 1 < len(E) else 10 ** 9; h = min(H, max(nx - t, 1), C.T - t); p = 1 + X[e, s, :h + 1].mean(0) - hedge * XB[e, :h + 1]; a = lvl * (1 - fee) * p
        gone = h == H or t + h >= C.T; W = np.zeros(C.N + 1); W[I[e, s]] = (1 + X[e, s, h]) / s.sum(); W[-1] = -hedge * (1 + XB[e, h]); W /= p[h]
        if gone: a[h] *= 1 - (np.abs(W) * c).sum(); W[:] = 0
        eq[t:t + h + 1] = a; eq[t + h + 1:] = a[h]; lvl0, lvl, cur, t_end = lvl, a[h], W, t + h; out.append((q[e], h, lvl / lvl0 - 1))
    d = eq[0:C.T + 1:24]; x = pd.Series(d[1:] / d[:-1] - 1, DAY[:len(d) - 1])
    return (x, pd.DataFrame(out, columns=["t", "h", "r"])) if trades else x
