"""Own rebuild of 'Strongest Few' from its description only. Needs data/panel.npz (days, tk, C total-return close, O same scale open, M member next session, MC market value, Q QQQ, co company key).
run()  -> daily returns of all 522 versions (each the average of its start-day parts), after costs. chain() -> yearly choice."""
from pathlib import Path
import sys, time
import numpy as np
D = Path(__file__).resolve().parent


def load():
    z = np.load(D / "data/panel.npz", allow_pickle=False); return {k: z[k] for k in z.files}


def rmean(x, n, mn):
    ok = np.isfinite(x); a = np.cumsum(np.where(ok, x, 0.0), 0, dtype=float); k = np.cumsum(ok, 0)
    a[n:] -= a[:-n].copy(); k = k.astype(float); k[n:] -= k[:-n].copy()
    return np.where(k >= mn, a / np.maximum(k, 1), np.nan)


def strengths(C, q, mn=1.0):
    """six rankings; C forward-filled only inside a listing (nan outside)"""
    T, n = C.shape; r = np.full_like(C, np.nan, float); r[1:] = C[1:] / C[:-1] - 1
    Q = np.where(np.isfinite(r), q[:, None], np.nan); w = 126
    mr, mq = rmean(r, w, 100), rmean(Q, w, 100)
    beta = (rmean(r * Q, w, 100) - mr * mq) / (rmean(Q * Q, w, 100) - mq * mq)
    bl = np.full_like(beta, np.nan); bl[1:] = beta[:-1]
    e = r - bl * Q; s = np.sqrt(np.maximum(rmean(e * e, 252, 126) - rmean(e, 252, 126) ** 2, 1e-12))
    lag = lambda x, k: np.vstack([np.full((k, n), np.nan), x[:-k]])
    f = {}
    for L in (126, 252):
        f[f"r{L}"] = C / lag(C, L) - 1; f[f"r{L}_21"] = lag(C, 21) / lag(C, L) - 1
        f[f"rm{L}"] = lag(rmean(e, L - 21, int((L - 21) * .75)), 21) / s
    return f


def order(f, ok, U, MC, co):
    """names of each evening from strongest to weakest; one line a company (the one with more history first in panel order), U=40: only the 40 largest"""
    T, n = f.shape; out = np.full((T, 60), -1, np.int16)
    for t in range(T):
        c = np.flatnonzero(ok[t])
        if U and len(c) > U: c = c[np.argsort(-np.nan_to_num(MC[t, c]), kind="stable")[:U]]
        c = c[np.isfinite(f[t, c])]; c = c[np.argsort(-f[t, c], kind="stable")]
        o = c[:60]; out[t, :len(o)] = o
    return out


def lists(od, S, N, K, t0):
    """names held after each evening's decision by the part whose turn it is (part = t mod S)"""
    T = len(od); H = np.full((T, N), -1, np.int16)
    for s in range(S):
        held = []
        for t in range(t0 + s, T, S):
            top = od[t]; top = top[top >= 0]; m = top[:N * K].tolist(); keep = [x for x in held if x in m]
            for x in m:
                if len(keep) >= N: break
                if x not in keep: keep.append(x)
            keep = keep[:N]; H[t, :len(keep)] = keep; held = keep
    return H


def weights(H, wt, MC, n):
    T, N = H.shape; W = np.zeros((T, n), np.float32); t, k = np.nonzero(H >= 0); j = H[t, k]
    v = np.ones(len(t)) if not wt else np.sqrt(np.nan_to_num(MC[t, j], nan=0) + 1.0)
    s = np.bincount(t, v, T); W[t, j] = v / s[t]; return W


def hold(W, F, S, t0, cost, delay=1, F2=None):
    """W[t] decided on evening t by part t mod S, filled at the close of t+delay, held (drifting) to the close of t+delay+S. Returns the average part's daily return.
    F = growth-ready closes, forward filled. Fill at next open: pass F2=opens."""
    T, n = W.shape; act = np.arange(t0, T - delay); a = act + delay; tot = np.zeros(T); cnt = np.zeros(T)
    P0 = (F2 if F2 is not None else F)[a]; g0 = W[act]; cash = 1 - g0.sum(1); prev = np.ones(len(a)); endw = np.full((T, n), 0, np.float32)
    P0 = np.where(np.isfinite(P0) & (P0 > 0), P0, 1.0)
    for j in range(0 if F2 is not None else 1, S + 1):
        d = a + j; ok = d < T
        if not ok.any(): break
        X = np.nan_to_num(F[d[ok]] if (F2 is None or j < S) else F2[d[ok]], nan=1.0)
        val = g0[ok] * (X / P0[ok]); G = val.sum(1) + cash[ok]; r = G / prev[ok] - 1
        np.add.at(tot, d[ok], r); prev[ok] = G
        if j == S:
            k = act[ok]; endw[k] = val / G[:, None]
    # turnover of the part when it acts again S sessions later
    first = np.abs(W[act]).sum(1); turn = first.copy(); later = act >= t0 + S
    turn[later] = np.abs(W[act[later]] - endw[act[later] - S]).sum(1)
    np.add.at(tot, a, -turn * cost)
    return tot / S, turn.mean() / S * 252


SETS = {"6m": ("r126", "r126_21", "rm126"), "12m": ("r252", "r252_21", "rm252"), "all": ("r126", "r126_21", "rm126", "r252", "r252_21", "rm252")}
NS, SS, KS = (3, 5, 7, 10, 15), (5, 21, 63), (1, 2, 3)


def run(p, cost=5e-4, ns=NS, ss=SS, only_u=(0, 40), wts=(0, 1), sets=SETS, ok=None, F2=None, delay=1, f=None, quiet=True):
    C = p["C"].astype(float); T, n = C.shape; q = np.zeros(T); q[1:] = p["Q"][1:] / p["Q"][:-1] - 1
    f = f or strengths(C, q); ok = (p["M"] & np.isfinite(C)) if ok is None else ok
    F = C.copy()
    for t in range(1, T): F[t] = np.where(np.isfinite(F[t]), F[t], F[t - 1])
    if F2 is not None: F2 = np.where(np.isfinite(F2) & (F2 > 0), F2, F)
    t0 = int(np.searchsorted(p["days"], np.datetime64("2010-12-20"))); R, info = [], []
    need = sorted({v for s in sets.values() for v in s}); od = {(v, u): order(f[v], ok, u, p["MC"], p["co"]) for v in need for u in only_u}
    t1 = time.time()
    for S in ss:
        for N in ns:
            for K in KS:
                for u in only_u:
                    if u and N * K > u: continue
                    H = {v: lists(od[v, u], S, N, K, t0) for v in need}
                    for wt in wts:
                        W = {v: weights(H[v], wt, p["MC"], n) for v in need}
                        for name, vs in sets.items():
                            x, tn = hold(sum(W[v] for v in vs) / len(vs), F, S, t0, cost, delay, F2); R.append(x.astype(np.float32)); info.append((name, N, S, K, wt, u, round(tn, 1)))
        if not quiet: print("S", S, len(info), round(time.time() - t1), "s", flush=True)
    return np.array(R), info


def chain(R, days, y0=2014, y1=2026, top=5, start="2011-01-01", back=None):
    y = days.astype("datetime64[Y]").astype(int) + 1970; out = np.zeros(len(days)); pick = {}
    for Y in range(y0, y1 + 1):
        m = (days >= np.datetime64(start)) & (y < Y) if back is None else (y < Y) & (y >= Y - back)
        sh = R[:, m].mean(1) / R[:, m].std(1); b = np.argsort(-sh, kind="stable")[:top]; pick[Y] = b.tolist(); out[y == Y] = R[b][:, y == Y].mean(0)
    k = y >= y0; return days[k], out[k], pick


def stat(d, r):
    r = np.asarray(r, float); e = np.cumprod(1 + r); yrs = len(r) / 252; cagr = e[-1] ** (1 / yrs) - 1; dd = (e / np.maximum.accumulate(np.r_[1, e])[1:] - 1).min(); y = d.astype("datetime64[Y]").astype(int) + 1970
    return dict(cagr=round(100 * cagr, 1), sharpe=round(r.mean() / r.std() * 252 ** .5, 2), dd=round(100 * dd, 1), vol=round(100 * r.std() * 252 ** .5, 1), years=" ".join(f"{Y % 100}:{100 * (np.prod(1 + r[y == Y]) - 1):.0f}" for Y in np.unique(y)))


def alpha(r, q):
    X = np.c_[np.ones(len(q)), q]; b, *_ = np.linalg.lstsq(X, r, rcond=None); e = r - X @ b
    # Newey-West, 21 lags
    u = X * e[:, None]; V = u.T @ u
    for l in range(1, 22): g = u[l:].T @ u[:-l]; V += (1 - l / 22) * (g + g.T)
    i = np.linalg.inv(X.T @ X); s = np.sqrt(np.diag(i @ V @ i)); return round(b[0] * 25200, 1), round(b[0] / s[0], 2), round(b[1], 2)


if __name__ == "__main__":
    # self-check on a made-up panel: one name that doubles, equal weights, no cost, must equal the name's own return
    T, n = 900, 6; rng = np.random.default_rng(0); d = np.arange(np.datetime64("2010-01-01"), np.datetime64("2010-01-01") + T); C = 100 * np.cumprod(1 + rng.normal(0, .01, (T, n)), 0); C[:, 0] = 100 * 1.003 ** np.arange(T)
    W = np.zeros((T, n), np.float32); W[:, 0] = 1; x, tn = hold(W, C, 5, 400, 0.0); assert np.allclose(x[410:], .003, atol=1e-6), x[410:415]
    H = lists(np.tile(np.array([2, 1, 0, 3, 4, 5]), (T, 1)), 5, 2, 1, 400); assert set(H[401]) == {1, 2}
    W[:, 1] = .5; W[:, 0] = .5; x, _ = hold(W, C, 5, 400, 0.0); r = C[1:] / C[:-1] - 1
    assert abs(x[420:].mean() - .5 * (.003 + r[419:, 1].mean())) < 2e-4
    print("self-check ok")
