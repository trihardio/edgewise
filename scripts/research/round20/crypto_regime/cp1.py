"""The best complement: each January, non-negative ridge tangency over the 70 plain books next to the mix, on earlier days only; traded the next year."""
from lib import *
from scipy.optimize import nnls
X = pd.read_parquet(D / "zoo1.parquet")["2020-09":"2026-11-30"].dropna(axis=1, how="all").fillna(0); m = pd.read_csv(D / "mix_base.csv", index_col=0, parse_dates=True).ret.reindex(X.index); F = pd.read_parquet(D / "facts.parquet"); st = F.corr90.rolling(730, min_periods=180).rank(pct=True).shift(1).reindex(X.index)
Zs = X / X.rolling(120, min_periods=60).std().shift(1).clip(lower=.002) * .10 / 365 ** .5; Zs = Zs.clip(-.1, .1).fillna(0)       # every book run at 10% yearly risk
def sr(x): return x.mean() / x.std() * 365 ** .5
def fit(tr, lam, withmix, wt=None):
    A = tr.copy(); 
    if withmix: A["MIX"] = (m / m.std() * .10 / 365 ** .5).reindex(tr.index).fillna(0)
    w = np.ones(len(A)) if wt is None else wt; B = A.to_numpy() * np.sqrt(w)[:, None]; S = B.T @ B / w.sum(); mu = (A.to_numpy() * w[:, None]).sum(0) / w.sum(); S = S + lam * np.trace(S) / len(S) * np.eye(len(S)); Lc = np.linalg.cholesky(S); th, _ = nnls(Lc.T, np.linalg.solve(Lc, mu)); return pd.Series(th, A.columns)
for wm in (0, 1):
    for lam in (.3, 1, 3, 10):
        for stw in (0, 1):
            o = []; last = None
            for y in range(2023, 2027):
                tr = Zs["2022" if wm else "2020-12":f"{y - 1}-12-29"]; w = (.25 + 1.5 * (st.reindex(tr.index).fillna(0) > 2 / 3)).to_numpy() if stw else None; th = fit(tr, lam, wm, w).drop("MIX", errors="ignore"); s = (tr * th).sum(axis=1).std() * 365 ** .5; o.append((Zs.loc[str(y)] * th).sum(axis=1) / max(s, 1e-9) * .10); last = th
            x = pd.concat(o); log("complement", f"mix-aware {wm} ridge {lam} state-weight {stw}", x); d = pd.concat([m, x], axis=1).dropna(); a, b = d.iloc[:, 0], d.iloc[:, 1]; print(f"    corr {a.corr(b):.2f}; mix {sr(a):.2f} with 20% risk {sr(.8 * a / a.std() + .2 * b / b.std()):.2f} 33% {sr(.67 * a / a.std() + .33 * b / b.std()):.2f}", last.nlargest(5).round(2).to_dict() if lam == 1 else "")
