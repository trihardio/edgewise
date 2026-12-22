"""Turn scores into a book that does not bet on shared moves: w = D^-1 C^-1 z, C = shrunk 90-day correlation, dollar neutral."""
from base import *


def optbook(P, S, top=80, win=90, shrink=.5, H=7, cap=.05, start="2021-06-01", beta_only=False, neutral=None):
    """S: score per day x coin in 'risk units' (higher = better). Gross 1 after the cap. neutral: list of frames whose exposure must be 0."""
    U = (P.uni(top) & S.notna()).to_numpy()
    r = P.c.pct_change(fill_method=None).clip(-.5, .5).to_numpy(np.float32)
    vol, s = P.vol.clip(lower=.01).to_numpy(), S.to_numpy()
    ns = [n.to_numpy() for n in (neutral or [])]
    W = np.zeros(s.shape)
    for t in range(P.idx.searchsorted(pd.Timestamp(start, tz="UTC")), len(W)):
        ix = np.nonzero(U[t])[0]
        if len(ix) < 15:
            continue
        z = s[t, ix].argsort().argsort() / (len(ix) - 1) - .5
        R = np.nan_to_num(r[t - win + 1:t + 1][:, ix])
        C = np.corrcoef(R.T)
        C = np.nan_to_num(C) * (1 - shrink)
        np.fill_diagonal(C, 1.)
        v = vol[t, ix]
        A = np.stack([1 / v] + [np.nan_to_num(n[t, ix] - np.nanmean(n[t, ix])) / v for n in ns])     # sum of weights = 0 in the space x = w*v
        Ci = np.linalg.inv(C)
        x = Ci @ z
        x -= Ci @ A.T @ np.linalg.solve(A @ Ci @ A.T + 1e-9 * np.eye(len(A)), A @ x)
        w = x / v
        w = np.clip(w / np.abs(w).sum(), -cap, cap)
        W[t, ix] = w / np.abs(w).sum()
    return hold(pd.DataFrame(W, P.idx, P.cols), H)


def lin(P, S, top=100, H=14, cap=.05, w=None):
    """Every coin held in proportion to its centred score rank over volatility, dollar neutral, gross 1."""
    iv = 1 / P.vol.clip(lower=.01)
    U = P.uni(top) & S.notna() & iv.notna()
    z = S.where(U).rank(axis=1, pct=True)
    iv = iv.where(U)
    z = z.sub((z * iv).sum(axis=1) / iv.sum(axis=1), axis=0) * iv
    z = z.where(U.sum(axis=1) >= 15)
    z = z.div(z.abs().sum(axis=1), axis=0).clip(-cap, cap).fillna(0)
    return hold(z, H)
