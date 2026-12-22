"""Learn the book, not the forecast. Every feature (linear fact, or a random nonlinear mix of all facts) is itself a small long/short
book held H days. A ridge-shrunk Markowitz mix of those books is refit every quarter on past daily book returns only."""
from base import *


class Rff:
    def __init__(self, P, L, cols, H=7, n_rand=2000, gammas=(.5, 1., 2.), seed=0, top=100, linear=True, dtype=np.float32):
        self.P, self.L, self.H = P, L, H
        self.d, self.s = L.d.to_numpy().astype(int), L.s.to_numpy().astype(int)
        ok = L["rank"].to_numpy() <= top
        self.ok = ok
        X = np.nan_to_num(L[cols].to_numpy(dtype)) * 2 * 3 ** .5 / 2                  # centred ranks to roughly unit variance / 2
        self.X, k = X, len(cols)
        rng = np.random.default_rng(seed)
        self.O = np.concatenate([rng.normal(size=(k, n_rand // len(gammas))) * g * 2 / k ** .5 for g in gammas], 1).astype(dtype) if n_rand else np.zeros((k, 0), dtype)
        self.b = rng.uniform(0, 2 * np.pi, self.O.shape[1]).astype(dtype)
        self.linear = linear
        self.cut = np.searchsorted(self.d, np.arange(len(P.idx) + 1))
        self.iv = np.nan_to_num(1 / np.clip(L.vol.to_numpy(), .01, None)).astype(dtype)      # no volatility known: no position
        n = P.net.to_numpy(np.float32)
        T, K = len(P.idx), self.O.shape[1] + (k if linear else 0)
        self.F = np.zeros((T, K), np.float32)
        for t in range(T - 1):
            Z, ix = self.z(t)
            if Z is None:
                continue
            h = min(H, T - 1 - t)
            self.F[t + 1:t + 1 + h] += n[t + 1:t + 1 + h][:, ix] @ Z / H

    def z(self, t):
        a = slice(self.cut[t], self.cut[t + 1])
        m = self.ok[a]
        if m.sum() < 15:
            return None, None
        X = self.X[a][m]
        Z = np.cos(X @ self.O + self.b) if self.O.shape[1] else np.zeros((len(X), 0), np.float32)
        if self.linear:
            Z = np.concatenate([Z, X * (.5 if self.O.shape[1] else 1)], 1)
        w = self.iv[a][m][:, None]
        Z = Z * w
        Z -= w * (Z.sum(0) / w.sum())                                                 # dollar neutral inside inverse-volatility space
        return Z / w.sum(), self.s[a][m]

    def fit(self, lams, step=3, start="2021-07-01", halflife=None, first="2020-09-15", mean_shrink=0.):
        """lams: ridge as a multiple of the average eigenvalue. Returns {lam: targets}."""
        idx, F = self.P.idx, self.F
        T = {l: np.zeros((len(idx), len(self.P.cols)), np.float32) for l in lams}
        f0 = idx.searchsorted(pd.Timestamp(first, tz="UTC"))
        for t0 in pd.date_range(start, idx[-1].tz_localize(None), freq=f"{step}MS", tz="UTC"):
            i, j = idx.searchsorted(t0), min(idx.searchsorted(t0 + pd.DateOffset(months=step)), len(idx))
            A = F[f0:i - 1].astype(np.float64)                                        # book returns up to day i-2: opens known by i-1
            if halflife:
                A = A * np.sqrt(.5 ** ((len(A) - 1 - np.arange(len(A))) / halflife))[:, None]
            n = len(A)
            mu = np.ones(n) if not halflife else np.sqrt(.5 ** ((n - 1 - np.arange(n)) / halflife))
            G = A @ A.T / n
            e, V = np.linalg.eigh(G)
            tr = e.clip(0).sum() / min(n, A.shape[1])
            B = np.stack([A.T @ (V @ ((V.T @ mu) / (e.clip(0) + l * tr))) / n for l in lams], 1)
            for t in range(i - 1, j - 1 if j < len(idx) else j):
                Z, ix = self.z(t)
                if Z is not None:
                    w = Z @ B
                    w /= np.abs(w).sum(0) + 1e-12
                    for q, l in enumerate(lams):
                        T[l][t, ix] = w[:, q]
        out = {}
        for l in lams:
            W = pd.DataFrame(T[l], idx, self.P.cols)
            out[l] = hold(W.clip(-.05, .05), self.H)
        return out
