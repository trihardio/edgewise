"""Ridge on ownership features, refit each January on earlier months only (last label must have ended). Reports yearly rank IC and top-decile excess; saves scores for the book."""
import numpy as np, pandas as pd, panel, lib
d = pd.read_parquet(panel.D / "feat.parquet"); dt = d.index.get_level_values(0); own = [c for c in d if c.split(".")[0] in __import__("feat").KS]; px = [c for c in d if c.startswith("mom") or c in ("vol60", "val", "hi250")]
SETS = {"own": own, "own chg": [c for c in own if not c.endswith("lvl")], "own lvl": [c for c in own if c.endswith("lvl")], "price": px, "own+price": own + px + ["issue"]}
Y = {k: d[f"x{k}"].clip(-.5, .8).groupby(level=0).rank(pct=True) - .5 for k in (20, 60)}; ts = sorted(dt.unique()); out, rows = {}, []
def fit(X, y, lam): return np.linalg.solve(X.T @ X + lam * len(X) * np.eye(X.shape[1]) * .0833, X.T @ y)
for sn, cols in SETS.items():
    X = d[cols].fillna(0).values.astype(float)
    for k in (20, 60):
        for lam in (.1, 1.0):
            s = pd.Series(np.nan, d.index); y = Y[k].values
            for yr in range(2013, 2027):
                cut = pd.Timestamp(f"{yr}-01-01") - pd.Timedelta(days=int(k * 1.5) + 5); tr = (dt < cut) & np.isfinite(y); te = dt.year == yr
                if tr.sum() < 1500 or not te.any(): continue
                s[te] = X[te] @ fit(X[tr], y[tr], lam)
            out[f"{sn}|{k}|{lam}"] = s; ok = s.notna(); g = pd.DataFrame(dict(s=s, x=d[f"x{k}"]))[ok].dropna(); ic = g.groupby(level=0).apply(lambda q: q.s.rank().corr(q.x.rank())); top = g.groupby(level=0).apply(lambda q: q.x[q.s >= q.s.quantile(.9)].mean()); b = max(1, k // 20); tt = lambda v: (lambda h: h.mean() / h.std() * len(h) ** .5)(v.groupby(np.arange(len(v)) // b).mean())
            new = ic.index >= "2020"; rows.append(dict(set=sn, k=k, lam=lam, ic_old=ic[~new].mean() * 100, t_old=tt(ic[~new]) if (~new).sum() > 5 else np.nan, ic_new=ic[new].mean() * 100, t_new=tt(ic[new]), top_old=top[~new].mean() * 100, tt_old=tt(top[~new]) if (~new).sum() > 5 else np.nan, top_new=top[new].mean() * 100, tt_new=tt(top[new]), **{str(a)[2:]: round(v * 100, 1) for a, v in top.groupby(top.index.year).mean().items()})); lib.log("ml", f"ridge {sn} k{k} lam{lam}", "refit yearly", f"ic {ic.mean():.3f}")
pd.DataFrame(out).to_parquet(panel.D / "ml1.parquet"); print(pd.DataFrame(rows).round(1).to_string(index=False))
