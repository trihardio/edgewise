"""Raw price check by year: flat bars, zero opens, jumps, last bars, and which report filers have no price series."""
import importlib.util as u, numpy as np, pandas as pd
RES = __import__("pathlib").Path(__file__).resolve().parents[2]
print({k: bool(u.find_spec(k)) for k in ("numba", "sklearn", "scipy")})
z = np.load(RES / "round19/ml_idx/data/px.npz"); ix = pd.DatetimeIndex(z["idx"]); i0 = ix.searchsorted(pd.Timestamp("2018-01-01"))
O, C, H, L, R, tr = (z[k][i0:] for k in ("O", "Cf", "H", "L", "R", "tr")); ix = ix[i0:]; y = ix.year; cols = np.array([c[4:] for c in z["cols"]])
for Y in range(2019, 2027):
    k = y == Y; o, c, h, l, t = O[k], C[k], H[k], L[k], tr[k]; r = c[1:] / c[:-1] - 1
    print(Y, k.sum(), "names", int(t.any(0).sum()), "flat%", round(100 * float(((o == c) & (h == l) & t).sum() / t.sum()), 1), "zeroO", int((t & ~(o > 0)).sum()),
          "O out", int((t & ((o > h * 1.001) | (o < l * .999))).sum()), "|r|>.4", int((abs(r) > .4).sum()), "Rnan", int((t & ~(R[k] > 0)).sum()))
last = pd.Series([ix[np.where(tr[:, j])[0][-1]] if tr[:, j].any() else pd.NaT for j in range(tr.shape[1])], index=cols)
print("last bar year", last.dt.year.value_counts().to_dict())
l = pd.read_parquet(RES / "round21/idx_reports/data/list.parquet"); l = l[l.name.str.lower() == "instance.zip"]
g = l.groupby("code").time.agg(["min", "max"]); m = g[~g.index.isin(cols)]; print("filers", len(g), "without a price column", len(m), m["max"].dt.year.value_counts().to_dict(), list(m.index)[:60])
x = l.sort_values("time").groupby(["code", "year", "per"]).agg(first=("time", "min"), last=("time", "max"), rep=("rep_time", "max"), n=("time", "size")); d = (x["last"] - x["first"]).dt.days
print("reports", len(x), "two uploads", int((x.n > 1).sum()), "file later than list date by >1d", float(((x["last"] - x.rep).dt.days > 1).mean()))
print("time hour", l.time.dt.hour.value_counts(normalize=True).round(2).sort_index().to_dict())
