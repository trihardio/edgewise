"""Rolling ridge on ranked facts: refit every month on all earlier coin-days (outcomes finished before the refit)."""
from lib import *

META = ("d", "s", "rank", "vol", "y1", "y3", "y7", "y14", "y28")


class ML:
    def __init__(self, P, name="long"):
        self.P, self.L = P, pd.read_parquet(HERE / f"data/{name}.parquet")
        self.feats = [c for c in self.L if c not in META]
        self.d = self.L.d.to_numpy().astype(int)
        self.X = self.L[self.feats].fillna(0).to_numpy(np.float32)

    def target(self, h, kind="volz"):
        y = self.L[f"y{h}"]
        g = y.groupby(self.d)
        if kind == "rank":
            return (g.rank(pct=True) - .5).to_numpy(np.float32)
        z = (y - g.transform("mean")) / (self.L.vol.clip(lower=.01) * np.sqrt(h))
        z = z.clip(-3, 3)
        return (z - z.groupby(self.d).transform("mean")).fillna(0).to_numpy(np.float32)

    def score(self, cols, h=7, lam=.1, top=100, kind="volz", start="2021-01-01", halflife=None, step="MS", sign=None):
        """lam: ridge penalty as a share of the mean diagonal of X'X. sign: dict fact->+-1 forces the sign (else 0)."""
        ix = [self.feats.index(c) for c in cols]
        ok = (self.L["rank"].to_numpy() <= top)
        X, y, d = self.X[:, ix], self.target(h, kind), self.d
        idx = self.P.idx
        out, B = np.full(len(d), np.nan, np.float32), {}
        # daily sufficient statistics, so a refit is one sum
        k = len(ix)
        XX, Xy = np.zeros((len(idx), k, k)), np.zeros((len(idx), k))
        cut = np.searchsorted(d, np.arange(len(idx) + 1))
        for t in range(len(idx)):
            a = slice(cut[t], cut[t + 1])
            m = ok[a]
            Z = X[a][m]
            if len(Z) >= 15:
                XX[t], Xy[t] = Z.T @ Z / len(Z), Z.T @ y[a][m] / len(Z)
        for t0 in pd.date_range(start, idx[-1].tz_localize(None), freq=step, tz="UTC"):
            i = idx.searchsorted(t0)                          # first weight day of the block; its scores use day i-1's close
            j = min(idx.searchsorted(t0 + pd.DateOffset(months=1 if step == "MS" else 12)), len(idx))
            last = i - 1 - h - 1                              # y of row t needs the open of day t+1+h
            w = np.ones(last) if halflife is None else .5 ** ((last - np.arange(last)) / halflife)
            A, b = np.tensordot(w, XX[:last], 1), w @ Xy[:last]
            beta = np.linalg.solve(A + (lam * np.trace(A) / k + 1e-6) * np.eye(k), b)
            B[t0] = beta
            a = slice(cut[i - 1], cut[j - 1] if j < len(idx) else cut[-1])
            out[a] = X[a] @ beta
        out[~ok] = np.nan
        self.B = pd.DataFrame(B, index=cols).T
        return self.wide(out)

    def wide(self, v):
        S = np.full((len(self.P.idx), len(self.P.cols)), np.nan)
        S[self.d, self.L.s.to_numpy().astype(int)] = v
        return pd.DataFrame(S, self.P.idx, self.P.cols)


def book(P, S, tops=(40, 80), Hs=(7, 14), q=.2, **kw):
    out = 0
    for top in tops:
        T = fifths(P, S.where(P.uni(top)), q, **kw)
        for H in Hs:
            out = out + hold(T, H)
    return out / len(tops) / len(Hs)
