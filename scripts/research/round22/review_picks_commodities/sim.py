"""Reviewer's own sizing, simulator, statistics and price facts. Signal at close t, fill at close t+1, earns from t+2. Written before the lab's code was opened."""
import numpy as np, pandas as pd
A = np.sqrt(252)
def sharpe(y): y = y.dropna(); return float(y.mean() / y.std() * A) if len(y) > 60 and y.std() > 0 else np.nan
def stats(y):
    y = y.dropna(); e = (1 + y).cumprod(); by = y.groupby(y.index.year); yy = by.apply(lambda g: (1 + g).prod() - 1); b = yy.idxmax()
    return dict(cagr=round(100 * (e.iloc[-1] ** (252 / len(y)) - 1), 2), sr=round(sharpe(y), 2), vol=round(100 * y.std() * A, 1), dd=round(100 * (1 - e / e.cummax().clip(lower=1)).max(), 1), nobest=round(sharpe(y[y.index.year != b]), 2)), " ".join(f"{str(k)[2:]} {100 * v:.0f}" for k, v in yy.items())
def vol(r): return (r.ewm(halflife=30, min_periods=40).std() * A).clip(lower=.04)
def rank(f, need=6): n = f.notna().sum(axis=1); return (2 * (f.rank(axis=1) - 1).div(n - 1, axis=0) - 1).where(n >= need)
def weights(f, r, smooth=10, risk=.10):  # equal risk a market: score / vol, gross free, average of the last ten daily targets
    w = (f / vol(r)).replace([np.inf, -np.inf], np.nan); q = np.sqrt((f ** 2).sum(axis=1)).replace(0, np.nan); return w.mul(risk).div(q, axis=0).fillna(0).rolling(smooth, min_periods=1).mean()
def scale(W, r, cap=1., risk=.10, look=60):  # set to 10% risk from what these weights would have made in the last 60 days, at most `cap` gross
    R = r.fillna(0).to_numpy(); w = W.to_numpy(); k = np.ones(len(w))
    for i in range(look, len(w)):
        s = (R[i - look + 1:i + 1] @ w[i]).std() * A; k[i] = risk / s if s > 1e-6 else 0
    g = np.abs(w).sum(axis=1); k = np.minimum(k, np.where(g > 0, cap / np.maximum(g, 1e-9), 0)); return W.mul(k, axis=0)
def run(W, r, cost, roll=None, lock=None, k=1., lag=1):
    """Target of close t filled at close t+lag. Positions drift with price between fills; locked or untraded days cannot trade."""
    T = W.shift(lag).fillna(0).to_numpy(); R = r.fillna(0).to_numpy(); c = cost.fillna(0).to_numpy() * k; ro = np.zeros_like(R) if roll is None else roll.fillna(0).to_numpy(float); lk = np.zeros(R.shape, bool) if lock is None else lock.fillna(True).to_numpy(bool)
    p = np.zeros(R.shape[1]); y = np.zeros(len(R)); tv = 0.; H = np.zeros_like(R)
    for i in range(len(R)):
        g = p @ R[i]; p = p * (1 + R[i]) / (1 + g); n = np.where(lk[i], p, T[i]); d = np.abs(n - p); y[i] = g - (d * c[i]).sum() - (2 * np.minimum(np.abs(p), np.abs(n)) * ro[i] * c[i]).sum(); tv += d.sum(); p = n; H[i] = p
    return pd.Series(y, W.index), tv / len(R) * 252, pd.DataFrame(H, W.index, W.columns)
def facts(r, rn=None, carry=None, first=None):
    """Price facts, high = expected to rise. r return of the held contract, rn of the next one."""
    x = np.log1p(r.clip(lower=-.9)); P = x.fillna(0).cumsum().where(r.notna().cumsum() > 0); s = r.rolling(252, min_periods=200).std(); F = {}
    m = lambda n: x.rolling(n, min_periods=int(n * .8)).sum()
    for n in (21, 63, 126, 252): F[f"trend {n}"] = m(n)
    F["trend 252 over risk"] = m(252) / s; F["trend 126 over risk"] = m(126) / s; F["trend 252 less 21"] = m(252) - m(21)
    F["near high 252"] = P - P.rolling(252, min_periods=200).max(); F["near high 252 over risk"] = F["near high 252"] / s
    for a, b in ((20, 100), (50, 200)): F[f"average {a} {b}"] = (P.rolling(a).mean() - P.rolling(b).mean()) / s
    for n in (63, 126, 252): lo, hi = P.rolling(n, min_periods=int(n * .8)).min(), P.rolling(n, min_periods=int(n * .8)).max(); F[f"channel {n}"] = (P - lo) / (hi - lo).replace(0, np.nan) * 2 - 1
    for n in (126, 252): F[f"skew {n}"] = -r.rolling(n, min_periods=int(n * .8)).skew()
    for n in (63, 252): F[f"calm {n}"] = -r.rolling(n, min_periods=int(n * .8)).std()
    for n in (5, 21): F[f"reversal {n}"] = -m(n)
    for n in (756, 1260): F[f"value {n // 252}y"] = -(P - P.shift(n)) / s
    M = x.groupby([x.index.year, x.index.month]).sum(); z = pd.DataFrame(np.nan, x.index, x.columns)
    for (y, mo) in M.index:
        h = M[(M.index.get_level_values(1) == mo) & (M.index.get_level_values(0) < y)]
        if len(h) >= 3: z.loc[(x.index.year == y) & (x.index.month == mo)] = h.mean().to_numpy()
    F["season"] = z
    if carry is not None:
        for n in (21, 63, 252): F[f"carry {n}"] = carry.rolling(n, min_periods=int(n * .6)).mean()
    if rn is not None:
        q = (r - rn).where(rn.notna())
        for n in (63, 126, 252): F[f"front against next {n}"] = q.rolling(n, min_periods=int(n * .7)).sum()
    return F
