"""17. Pruning the menu with rolling choices: each January one book per bet (highest past Sharpe among twins above a weekly correlation), and what 68 accounts look like after a year if none of them has an edge."""
from r7 import *
def roll(prune, years=range(2023, 2027)):
    r, n = [], []
    for y in years:
        h = X.loc["2019":f"{y-1}-12-31", ks]; h = h.loc[:, h.notna().sum() >= 364]; h = h.loc[:, h.mean() * 365 > .04]; sh = (h.mean() / h.std()).sort_values(ascending=False); c = h.resample("W").sum(min_count=4).corr(min_periods=30).fillna(0)
        keep = []
        for k in sh.index:
            if prune is None or not keep or c.loc[k, keep].max() < prune: keep.append(k)
        w = 1 / h[keep].std().clip(lower=.08 / 365 ** .5); w /= w.sum(); r.append((X.loc[str(y), keep].fillna(0) * w).sum(axis=1)); n.append(len(keep))
    return pd.concat(r)[:"2026-11-30"], n
b, n0 = roll(None); print("all books, equal risk:", n0, M.summ(b))
for p in (.9, .7, .5, .35): a, n = roll(p); k = b.std() / a.std(); d = a * k - b; print(f"one per bet above {p}:", n, M.summ(a), "gain at equal swings", round(36500 * d.mean(), 2), M.boot(d))
S = {k: P.plan.get(COL.get(k), np.nan) for k in ks}; sr = np.array([(S[k] - .04) / (W5[k].std() * 52 ** .5) if S[k] == S[k] else 0. for k in ks]); Lc = np.linalg.cholesky(C.to_numpy() * .98 + np.eye(len(ks)) * .02 if np.linalg.eigvalsh(C.to_numpy()).min() > 0 else (lambda v, q: np.diag(1 / np.sqrt(((q * np.clip(v, .02, None)) @ q.T).diagonal())) @ ((q * np.clip(v, .02, None)) @ q.T) @ np.diag(1 / np.sqrt(((q * np.clip(v, .02, None)) @ q.T).diagonal())))(*np.linalg.eigh(C.to_numpy())))
z = np.random.default_rng(1).standard_normal((20000, len(ks))) @ Lc.T
for y in (.5, 1., 2.): q = z / y ** .5; print(f"after {y} years: if no book has an edge, {(q > 1).mean() * len(ks):.0f} of {len(ks)} show a Sharpe above 1 and the best shows {np.median(q.max(1)):.1f}; with the planned edges {100 * ((q + sr) < 0).mean():.0f}% are under bills, and the six together are under bills with chance {100 * ((q + sr)[:, [ks.index(k) for k in ks if k in s6]].mean(1) < 0).mean():.0f}%")
