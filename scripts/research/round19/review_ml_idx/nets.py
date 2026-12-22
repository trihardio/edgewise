"""Own yearly refits: six groups of four small nets, trained on every fifth session since 2003 whose label ended before the year."""
import sys, pathlib, warnings; ME = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ME.parent / "ml_crypto/data/pylib")); warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from sklearn.neural_network import MLPRegressor
tag = sys.argv[1]; seed0 = int(sys.argv[2]); off = int(sys.argv[3]); scaled = len(sys.argv) > 4   # scaled: label divided by its spread, as the lab does
d = np.load(ME / "data/facts.npz"); M, G, i = d["M"], d["G"], d["i"]
if tag in "pqrsu": M[:, list(d["names"]).index("price")] = 0   # split-adjusted price before 2020 gives away later splits: dropped from the final sets
days = pd.DatetimeIndex(np.load(ME / "data/panel.npz")["days"])
groups = [("x20", 0), ("x60", 0), ("x120", 0), ("tr", 0), ("tr", 1), ("x60", 1)]
P = np.full((len(groups), len(i)), np.nan, np.float32); f = ME / f"data/pred_{tag}.npy"
if f.exists(): P = np.load(f)
for y in range(2010, 2027):
    a, b = np.searchsorted(days, [pd.Timestamp(y, 1, 1), pd.Timestamp(y + 1, 1, 1)]); te = np.flatnonzero((i >= a) & (i < b))
    if np.isfinite(P[-1, te[0]]): continue
    base = (i % 5 == off) & (i >= np.searchsorted(days, pd.Timestamp("2003-01-01")))
    for gi, (l, m) in enumerate(groups):
        t = np.flatnonzero(base & (d["e_" + l] < a) & np.isfinite(d["y_" + l])); X = np.hstack([M[t], G[i[t]]]) if m else M[t]; Z = np.hstack([M[te], G[i[te]]]) if m else M[te]
        p = 0; Yt = d['y_' + l][t]; Yt = Yt / Yt.std() if scaled else Yt
        for s in range(4): p = p + MLPRegressor(hidden_layer_sizes=(32, 16), alpha=1, batch_size=1024, learning_rate_init=1e-3, max_iter=8, random_state=seed0 + 10 * gi + s).fit(X, Yt).predict(Z)
        P[gi, te] = p / 4
    np.save(f, P); print(y, len(t), "rank corr with x60:", [round(pd.Series(P[k, te]).corr(pd.Series(d["y_x60"][te]), method="spearman"), 3) for k in range(6)], flush=True)
