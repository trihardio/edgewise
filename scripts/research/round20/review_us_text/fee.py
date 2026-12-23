"""Own borrow model: today's IBKR fee on facts known for every past day. Fit on names that pass the size filter; fee = binned mean (isotonic) of the fitted log fee."""
import numpy as np, pandas as pd, pickle
from pathlib import Path
from scipy.optimize import isotonic_regression
H = Path(__file__).parent / "data"; B = Path(__file__).parents[1] / "us_text/data/borrow/usa_2026-12-23.txt"
z = np.load(H / "p.npz"); T = len(z["days"]); t = T - 1
q = [l.rstrip("\n").split("|") for l in open(B, encoding="utf-8", errors="replace") if not l.startswith("#")]
q = pd.DataFrame([(a[0].replace(" ", ""), float(a[6]) if a[6] not in ("", "NA") else np.nan, a[7]) for a in q if a[1] == "USD"], columns=["s", "fee", "av"]).dropna().drop_duplicates("s").set_index("s")
def feats(z, t):
    age = np.minimum(t - z["first"], 1260) if np.ndim(t) == 0 else None
    d = np.where(np.isfinite(z["DV"][t]), z["DV"][t], np.nan)
    x = np.c_[np.log(z["MC"][t]), np.log(z["Pf"][t]), np.log(np.clip(z["sd"][t], .003, .2)), np.log(d), np.clip(z["m126"][t], -2, 2), np.log1p(age)]
    return np.c_[x, np.clip(x[:, 4], 0, None), x[:, 0] * x[:, 2]]
if __name__ == "__main__":
    z = {k: z[k] for k in z.files}; X = feats(z, t); s = [str(a).replace("-", "") for a in z["YS"]]; y = q.fee.reindex(s).values; av = q.av.reindex(s).values
    ok = (z["MC"][t] >= 3e8) & (z["Pf"][t] >= 3) & (z["DV"][t] >= 2e6); print("universe today", ok.sum(), "with a fee", (ok & np.isfinite(y)).sum())
    g = ok & np.isfinite(y) & np.isfinite(X).all(1); med = X[g].mean(0); A = np.c_[np.ones(g.sum()), X[g] - med]; ly = np.log(np.clip(y[g], .25, 300))
    b = np.linalg.lstsq(A, ly, rcond=None)[0]; p = A @ b; print("rank corr", pd.Series(p).corr(pd.Series(ly), method="spearman").round(3))
    o_ = np.argsort(p); iso = (p[o_], isotonic_regression(np.clip(y[g], 0, 300)[o_]).x); f = np.interp(p, *iso)
    o = pd.DataFrame(dict(m=f, y=y[g])); o["b"] = pd.cut(o.m, [0, .4, .7, 1, 2, 3, 5, 10, 300]); print(o.groupby("b", observed=True).y.agg(["size", "mean", "median", lambda v: (v > 3).mean(), lambda v: (v > 20).mean()]).round(2).to_string())
    pickle.dump(dict(b=b, med=med, iso=iso), open(H / "fee.pkl", "wb"))
    F = np.full(z["MC"].shape, np.nan, "f4")
    for u in range(T):
        x = feats(z, u); x[:, 3] = np.where(np.isfinite(x[:, 3]), x[:, 3], np.log(np.clip(z["MC"][u], 1e6, None)) * .95 - 4.0)   # no volume: about 0.7% of cap a day
        x = np.where(np.isfinite(x), x, med); F[u] = np.interp(b[0] + (x - med) @ b[1:], *iso)
    np.save(H / "fee.npy", F)
