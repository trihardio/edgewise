"""Peers learned from the last 250 sessions of residual returns. Does a stock that lags its own peers catch up?"""
from ln import *
p = load("2005-01-01", ("O", "Cf", "U", "tr", "sec")); C = pd.DataFrame(p["Cf"]); r = np.clip(C.pct_change().to_numpy("float32"), -.35, .35); U = p["U"]; T, N = r.shape
mk = np.nanmedian(np.where(U, r, np.nan), 1); e = r - np.nan_to_num(mk)[:, None]
G = {(k, n): np.full((T, N), np.nan, "float32") for k in (5, 10) for n in (1, 5, 20, 60)}; lg = np.log(C.to_numpy("float32")); mv = {n: np.vstack([np.full((n, N), np.nan, "float32"), lg[n:] - lg[:-n]]) for n in (1, 5, 20, 60)}
for t0 in range(260, T, 21):
    w = e[t0 - 250:t0]; u = np.where(U[t0 - 1] & (np.isfinite(w).mean(0) > .8) & (np.nanstd(w, 0) > .005))[0]
    if len(u) < 25: continue
    z = np.nan_to_num(w[:, u]); z = (z - z.mean(0)) / z.std(0); c = z.T @ z / 250; np.fill_diagonal(c, -1)
    o = np.argsort(-c, 1)
    for K in (5, 10):
        W = np.zeros_like(c); np.put_along_axis(W, o[:, :K], np.clip(np.take_along_axis(c, o[:, :K], 1), 0, 1), 1); W /= np.maximum(W.sum(1, keepdims=True), 1e-6)
        for n in (1, 5, 20, 60): b = slice(t0, min(T, t0 + 21)); G[K, n][b][:, u] = np.nan_to_num(mv[n][b][:, u]) @ W.T
np.savez_compressed(D / "peers.npz", **{f"p{k}_{n}": v for (k, n), v in G.items()})
for K in (5, 10):
    for n in (1, 5, 20, 60):
        for h in (5, 20):
            show(f"K{K} peer{n} h{h}", ydec(p, G[K, n], h)); show(f"K{K} gap{n} h{h}", ydec(p, G[K, n] - mv[n], h))
log("a1_peers", 32, "peer return and lag gap, top decile map")
