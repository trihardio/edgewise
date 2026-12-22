"""Stage 15: nonlinear models on the clean mid-size slices: random-feature mixes, shrunk trees, a small neural net ensemble."""
from sdf import *
from sklearn.neural_network import MLPRegressor
P = Panel(); W = pd.read_parquet(ME / "data/wide.parquet")
cols = [c for c in W if c not in META and c[:2] not in ("L_", "M_") and c != "up14" and c not in POS]; W = W[cols + list(META)]
P.uni = lambda top, *_: P.rank <= 300
SB = dict(learning_rate=.01, num_leaves=8, feature_fraction=.1, min_data_in_leaf=3000)
RF = dict(boosting="rf", num_leaves=16, feature_fraction=.1, min_data_in_leaf=1500)
X = {}
def mlp(L, h=14):
    x, y, d, idx = np.nan_to_num(L[cols].to_numpy(np.float32)), target(L, h, "volz"), L.d.to_numpy().astype(int), P.idx
    out = np.full(len(d), np.nan)
    for t0 in pd.date_range("2021-07-01", idx[-1].tz_localize(None), freq="6MS", tz="UTC"):
        i, j = idx.searchsorted(t0), min(idx.searchsorted(t0 + pd.DateOffset(months=6)), len(idx))
        tr, te = (d <= i - h - 3) & np.isfinite(y), (d >= i - 1) & (d < (j - 1 if j < len(idx) else j))
        out[te] = sum(MLPRegressor(hidden_layer_sizes=(32, 16), alpha=3., batch_size=1024, learning_rate_init=5e-4, max_iter=6, random_state=s).fit(x[tr] * 3, y[tr]).predict(x[te] * 3) for s in range(5))
    return out
for lo, hi in ((40, 150), (60, 150)):
    L = W[(W["rank"] > lo) & (W["rank"] <= hi)].reset_index(drop=True); g = L.groupby("d")
    for c in cols: L[c] = (g[c].rank(pct=True) - .5).astype(np.float32)
    D = Rff(P, L, cols, 14, 2000, top=9999).fit((3., 10., 100.))
    for l, T in D.items(): x = pnl(P, T); X[lo, f"rff{l}"] = x; log("s15", f"{lo}-{hi} random features lam{l}", x)
    del D
    for nm, v in (("shrunk boost h14", roll(P, L, cols, 14, par=SB, rounds=200)), ("shrunk boost h28", roll(P, L, cols, 28, par=SB, rounds=200)),
                  ("rf h14", roll(P, L, cols, 14, par=RF, rounds=200)), ("neural net x5 h14", mlp(L))):
        x = pnl(P, lin(P, wide(P, L, v), H=14)); X[lo, nm] = x; log("s15", f"{lo}-{hi} {nm}", x)
        T = lin(P, wide(P, L, v), H=14); T.astype(np.float32).to_parquet(ME / f"data/T15_{lo}_{nm.replace(' ', '_')}.parquet")
pd.to_pickle(X, ME / "data/X15.pkl")
