"""Mixing rules for books of facts: each quarter, weights per fact from that fact's own past book returns (gross), nothing else."""
from eng8 import *


def rule(nm, A, per):
    """A: past returns (time x facts). per: rows a year. Returns one weight per fact, in units of 'book of volatility 1'."""
    sd = A.std(0) + 1e-12
    Z = A / sd
    n = len(A)
    if nm.startswith("hl"):                                   # hl365_ridge10: half-life in days, then the inner rule
        hl, nm = nm[2:].split("_", 1)
        w = np.sqrt(.5 ** ((n - 1 - np.arange(n)) / (float(hl) * per / 365)))
        w *= np.sqrt(n / (w ** 2).sum())
        Z = Z * w[:, None]; mu = (Z * w[:, None]).mean(0)
    else:
        mu = Z.mean(0)
    t = mu * np.sqrt(n)
    if nm == "mean":
        b = mu
    elif nm == "sign":
        b = np.sign(mu)
    elif nm == "soft2":
        b = np.sign(t) * np.maximum(np.abs(t) - 2, 0)
    elif nm == "maximin":                                      # worst of the last three years, or nothing when they disagree
        k = max(1, min(3, n // per)); S = np.stack([Z[n - (i + 1) * per:n - i * per].mean(0) for i in range(k)]) if n >= per else mu[None]
        b = np.where((S > 0).all(0), S.min(0), np.where((S < 0).all(0), S.max(0), 0))
    elif nm.startswith("ridge"):
        l = float(nm[5:]); G = Z.T @ Z / n
        b = np.linalg.solve(G + l * np.eye(len(G)), mu)
    return b / sd / (np.abs(b).sum() + 1e-12)


def chain(R, names, cols, step=3, start="2021-07-01", first="2020-09-15", per=365, cap=.05, smooth=True, zmask=None):
    """R: Rff without random features. Returns {rule: targets}."""
    idx, F = R.P.idx, R.F
    f0 = idx.searchsorted(pd.Timestamp(first, tz="UTC"))
    T = {k: np.zeros((len(idx), len(R.P.cols)), np.float32) for k in names}; B = {}
    for t0 in pd.date_range(start, idx[-1].tz_localize(None), freq=f"{step}MS", tz="UTC"):
        i, j = idx.searchsorted(t0), min(idx.searchsorted(t0 + pd.DateOffset(months=step)), len(idx))
        A = F[f0:i - 1].astype(np.float64)
        b = np.stack([rule(k, A, per) for k in names], 1)
        for q, k in enumerate(names):
            B[k, t0] = b[:, q]
        for t in range(i - 1, j - 1 if j < len(idx) else j):
            Z, ix = R.z(t)
            if Z is not None:
                w = Z @ b; w = np.clip(w / (np.abs(w).sum(0) + 1e-12), -cap, cap)
                for q, k in enumerate(names):
                    T[k][t, ix] = w[:, q]
    return {k: hold(pd.DataFrame(v, idx, R.P.cols), R.H) if smooth else pd.DataFrame(v, idx, R.P.cols) for k, v in T.items()}, pd.DataFrame(B, index=cols)
