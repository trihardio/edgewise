"""Net scores put on my panel: the round 19 lab's six saved yearly walk-forward net groups, and five net sets the round 19 reviewer trained on facts of his own."""
import numpy as np, pandas as pd
from core import *
z = np.load(ME / "data/panel.npz"); days = pd.DatetimeIndex(z["days"]); nm = list(z["names"]); at = {n: k for k, n in enumerate(nm)}
def put(dd, cc, i, j, v):
    a = days.get_indexer(pd.DatetimeIndex(dd))[i]; b = np.array([at.get(c, -1) for c in cc])[j]; k = (a >= 0) & (b >= 0) & np.isfinite(v); o = np.full((len(days), len(nm)), np.nan, "float32"); o[a[k], b[k]] = v[k]
    return pd.DataFrame(o).rank(axis=1, pct=True).to_numpy("float32")
p = np.load(R19 / "ml_idx/data/px.npz", allow_pickle=True); L = pd.read_parquet(R19 / "ml_idx/data/long.parquet", columns=["i", "j"]); cc = [str(c)[4:] for c in p["cols"]]
o = 0
for g in ("x20", "x60", "x120", "tr", "trm", "x60m"): o = o + put(p["idx"], cc, L.i.to_numpy(), L.j.to_numpy(), np.load(R19 / f"ml_idx/data/pred_n_{g}.npy"))
np.save(ME / "data/net_lab.npy", o / 6); print("lab nets", np.isfinite(o).sum(1)[days.year >= 2010].mean())
q = np.load(R19 / "review_ml_idx/data/panel.npz"); f = np.load(R19 / "review_ml_idx/data/facts.npz"); fi, fj = f["i"], f["j"]; dd, nn = q["days"], [str(c) for c in q["names"]]
for s in "pqrsu":
    P = np.load(R19 / f"review_ml_idx/data/pred_{s}.npy"); o = 0
    for g in range(6): o = o + put(dd, nn, fi, fj, P[g])
    np.save(ME / f"data/net_{s}.npy", o / 6); a = np.load(ME / "data/net_lab.npy"); k = np.isfinite(a) & np.isfinite(o); print(s, k.sum(), np.isfinite(o).sum(), "corr with lab score", np.corrcoef(a[k], o[k])[0, 1].round(3))
