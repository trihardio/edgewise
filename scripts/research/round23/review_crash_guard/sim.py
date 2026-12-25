"""Three-year paths for the crash rule, on top of the round 22 reviewer's own.py (same blocks, same errors in the means). My additions: money kept off the exchanges, its interest, and a crash loss drawn from the size the books really had on some day."""
import sys; sys.path.insert(0, "scripts/research/round22/review_portfolio"); from own import *
def paths(R, w, m, T, fu, loss, keep=1., cash=0., crash=.1, joint=.5, fail=.015, edge="plan", L=42, N=8000, seed=1, twin=.8, across=.3, upkeep=None):
    """loss: crash losses as shares of the crypto money (one number or an array to draw from). keep: share of the crypto money on the exchanges. A loss above keep (or that leaves less than `upkeep`) takes keep and no more."""
    rng = np.random.default_rng(seed); X = R.loc["2016-01-01":END]; n = len(X); b = list(w.index); pl = np.array([PLACE[k] for k in b]); days = 1095; first = X.index.get_loc(pd.Timestamp("2024-07-01")); k = -(-days // L)
    A = X[b]; A = A - A.mean().where(pl != "cr", A.iloc[first:].mean()); V = np.array(A, np.float32); own = {q: V[np.isfinite(V[:, q]), q] for q in range(len(b))}
    for q in range(len(b)):
        hole = ~np.isfinite(V[:, q])
        if pl[q] != "cr" and hole.any(): V[hole, q] = rng.choice(own[q], hole.sum())
    st = rng.integers(0, n, (N, k)); sc = np.where(st >= first, st, rng.integers(first, n, (N, k))); step = np.arange(L); ix = ((st[:, :, None] + step) % n).reshape(N, -1)[:, :days]; ic = (first + (sc[:, :, None] - first + step) % (n - first)).reshape(N, -1)[:, :days]
    hit = rng.random((N, days)) < crash / 365; j0 = X.index.get_loc(pd.Timestamp("2020-02-20"))
    for a, d in zip(*np.nonzero(hit)):
        if rng.random() < joint: z = min(41, days - d); ix[a, d:d + z] = j0 + np.arange(z)
    t = T.loc[b]; p = t["plan"].to_numpy(float); c0 = np.where(pl == "cr", 0., CASH); mu = p if edge == "plan" else np.where(p > c0, c0 + (p - c0) / 2, p)
    C = np.where(pl[:, None] == pl, twin, across); np.fill_diagonal(C, 1.); M = mu + (rng.standard_normal((N, len(b))) @ np.linalg.cholesky(C).T) * (t.vol / np.sqrt(t.years + 2)).to_numpy(float)
    gone = rng.random((N, 2)) < 1 - (1 - fail) ** 3; when = np.where(gone, rng.integers(0, days, (N, 2)), days + 9)
    la = np.atleast_1d(np.asarray(loss, float)); up = np.zeros(len(la)) if upkeep is None else np.asarray(upkeep, float); pick = np.random.default_rng(seed + 900).integers(0, len(la), int(hit.sum())); x = la[pick]; x = np.where(x > keep - up[pick], keep, x)
    H = np.zeros((N, days), np.float32); H[hit] = -x; pots = {}
    for q in ("cr", "id", "us"):
        o = np.nonzero(pl == q)[0]; u = w.to_numpy()[o] / m[q]; r = (V[:, o] @ u.astype(np.float32))[ic if q == "cr" else ix] + ((M[:, o] @ u) / 365)[:, None].astype(np.float32) - ((fu - 1) * FIN / 365 if q == "us" else 0.)
        pots[q] = np.maximum(np.where(hit, H, r + (1 - keep) * cash / 365) if q == "cr" else r, -1.)
    W = np.empty((N, days), np.float32); val = np.ones(N)
    for y in range(3):
        s = slice(365 * y, 365 * y + 365); tot = np.full((N, 365), 1 - m.sum())
        for q, r in pots.items():
            e = m[q] * np.cumprod(1 + r[:, s], 1)
            if q == "cr":
                for z in (0, 1): e = np.where((when[:, z] // 365 == y)[:, None] & (np.arange(s.start, s.stop) >= when[:, z][:, None]), e * (1 - keep / 2), e)
            tot = tot + e
        W[:, s] = val[:, None] * tot; val = W[:, s.stop - 1].astype(float)
    fall = 100 * (1 - W / np.maximum(np.maximum.accumulate(W, 1), 1)).max(1); g = 100 * (np.maximum(val, 1e-9) ** (1 / 3) - 1)
    return dict(yr=float(np.percentile(g, 50)), bad=float(np.percentile(fall, 95)), half=100 * float((fall >= 50).mean()))
def gain(r, b, f=4.): return ((r["yr"] - f) / r["bad"] / ((b["yr"] - f) / b["bad"]) - 1) * (b["yr"] - f)          # round 22's yardstick
