"""Is a bad stretch of a real book a warning? Every book of the portfolio table and every fact, after its first year. For look-backs of 30 to 730 days: next 21 days' return (in swings of the book) after a trailing Sharpe under -1, under -0.5, under 0, against the rest of the SAME book.
Each book is compared with itself, so good and bad books do not mix. Luck: the same after shuffling its 21-day blocks. One vote a book family (weekly correlation over 0.7 = one)."""
from c import *
R = pd.read_parquet(RS / "round22/portfolio/data/R.parquet")[:"2026-11-30"]; n1 = pd.read_parquet(FB / "data/n1_facts.parquet"); n1 = n1[[c for c in n1 if c.endswith("|1")]]; gt = pd.read_parquet(FB / "data/gate_R.parquet"); gt = gt[[c for c in gt if c.endswith("|1")]]
import os; sys.path.insert(0, str(RS / "round22/portfolio")); import mix22 as M; rng = np.random.default_rng(1)
def fam(X):
    w = X.resample("W").sum(min_count=1); c = w.corr(min_periods=26).fillna(0); keep = []
    for n in X.notna().sum().sort_values(ascending=False).index:
        if all(c.loc[n, k] < .7 for k in keep): keep.append(n)
    return keep
def stat(x, L, thr):
    """mean of the next 21 days after a bad stretch minus the book's other days, in yearly Sharpe units; number of days bad"""
    c = np.r_[0, np.cumsum(x)]; n = len(x); t = np.arange(L, n - 21); s = x.std(); q = (c[t] - c[t - L]) / (s * (L * 365) ** .5) * 365 / 1; nx = (c[t + 21] - c[t]) / 21 / s * 365 ** .5; b = q < thr
    return (nx[b].mean() - nx[~b].mean(), b.sum(), nx[b].mean()) if 20 < b.sum() < len(b) - 20 else (np.nan, 0, np.nan)
def block(x): g = rng.integers(0, len(x), len(x) // 21 + 1); return x[(g[:, None] + np.arange(21)).ravel()[:len(x)] % len(x)]
G = {f"books {p}": R[fam(R[[c for c in R if M.PL.get(c) == p]])] for p in ("cr", "id", "us")} | {"coin facts": n1[fam(n1)], "Gate facts": gt[fam(gt)]}; rows = []
for L in (30, 60, 90, 180, 365, 730):
    for thr in (-1., -.5, 0.):
        o = [L, thr]; pool, lk = [], []
        for nm, X in G.items():
            S = [v for c in X if len(v := X[c].dropna().to_numpy()) > max(500, L + 300)]; S = S + [-v for v in S] if "facts" in nm else S; a = np.array([stat(v, L, thr) for v in S]); d = a[:, 0]; ok = np.isfinite(d); l = [np.nanmean([stat(block(v), L, thr)[0] for v in S]) for _ in range(20)]; o += [ok.sum(), round(np.nanmean(d), 2), round(np.mean(l), 2), round(np.nanmean(a[:, 2]), 2)]; pool.append(np.nanmean(d) - np.mean(l)); lk.append(np.std(l))
        rows.append(o + [round(np.mean(pool), 2), round(np.mean(pool) / (np.sqrt(np.sum(np.square(lk))) / len(lk)), 1)]); 
C = ["L", "under"] + [f"{g[:2]+g[-2:]}_{k}" for g in G for k in ("n", "diff", "luck", "next")] + ["pooled", "t_luck"]; t = pd.DataFrame(rows, columns=C); t.to_csv(D / "s3b.csv", index=False); print({k: v.shape[1] for k, v in G.items()}); print(t.to_string(index=False)); log([["s3b bad stretch", f"{a.L} {a.under}", a.pooled, f"t {a.t_luck}"] for a in t.itertuples()])
