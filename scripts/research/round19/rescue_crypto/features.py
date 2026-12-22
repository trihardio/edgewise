"""Rows = coin-days with volume rank <= 150. Features: how often each bad rule fired in the last 3 and 14 days, and plain daily facts."""
from common import *
import edge_map as E
import book as BK
B = BK.Book(seal=None)
days = B.P["close"].index; cols = B.P["close"].columns; ND = len(days)
rank = rank_daily().reindex(columns=cols)
U = (rank <= 150).to_numpy()
di, ci = np.nonzero(U)
base = {k: v for k, v in B.F.items() if k not in ("age",)}
base["lage"] = np.log(B.F["age"])
Xb = np.stack([v.to_numpy(np.float32)[di, ci] for v in base.values()], 1)
x = pd.read_parquet(DATA / "events_all.parquet", columns=["rule", "e", "key"])
cm = {k: i for i, k in enumerate(cols)}
x["c"] = x["key"].map(cm).astype(np.int32); x["d"] = (x["e"] - 1) // 24
feats, nm = [], []
for ru, g in x.groupby("rule", observed=True):
    M = np.zeros((ND + 1, len(cols)), np.float32); np.add.at(M, (np.minimum(g["d"].to_numpy(), ND), g["c"].to_numpy()), 1); M = M[:ND]
    cs = np.vstack([np.zeros((1, len(cols)), np.float32), M.cumsum(0)])
    for w in (3, 14):
        r = cs[1:] - cs[np.maximum(np.arange(ND) + 1 - w, 0)]
        feats.append(np.log1p(r[di, ci])); nm.append(f"{ru}#{w}")
Xr = np.stack(feats, 1)
np.savez(DATA / "feat.npz", Xb=Xb, Xr=Xr, di=di, ci=ci, nb=np.array(list(base)), nr=np.array(nm))
print(Xb.shape, Xr.shape, np.isfinite(Xb).mean(0).round(2).min())
