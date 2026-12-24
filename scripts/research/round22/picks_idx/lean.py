"""The four learned scores on newrank.FACTS only (daily bars and foreign buying, nothing the app cannot feed tomorrow).
   lean.py walk          refit each January 2012 to 2026 on finished results only -> data/ml2_lean.parquet
   lean.py models 2027   the four forests for that year, trained on every result finished before it -> models_2027.npz, checked against LightGBM"""
import warnings; warnings.filterwarnings("ignore")
from base import *
sys.path.insert(0, str(RES / "round19/ml_crypto/data/pylib")); import lightgbm as lgb
import newrank as Q
days = pd.DatetimeIndex(np.load(D / "days.npy")); T = len(days); P = dict(learning_rate=.03, num_leaves=15, min_data_in_leaf=1000, feature_fraction=.5, bagging_fraction=.6, bagging_freq=1, lambda_l2=30., verbose=-1, num_threads=4, max_bin=63)
def frames(cut=None):
    F = lambda q: pd.DataFrame(np.load(D / f"{q}.npy").T.astype("float32"), days)[slice(cut)]; names = np.load(D / "names.npy"); f = {q: pd.read_parquet(D / f"f_{q}.parquet").reindex(index=days, columns=names)[slice(cut)].set_axis(range(len(names)), axis=1) for q in ("net", "value")}
    return {**{q: F(q) for q in "CHRV"}, "X": pd.Series(np.load(D / "X.npy"), days)[slice(cut)], "net": f["net"], "val": f["value"]}
def rows():
    u = pd.read_parquet(D / "uni.parquet", columns=["i", "j", "year", "f20"]); u = u[u.year >= 2010].reset_index(drop=True); i, j = u.i.to_numpy(), u.j.to_numpy(); X, _ = Q.facts(frames(), lambda f: f.to_numpy("float32")[i, j]); return u, pd.DataFrame({k: X[k] for k in Q.FACTS})
def goals(u): f = u.f20.clip(-.4, .8); r = u.groupby("i").f20.rank(pct=True); return {"rank": ("l2", r), "ret": ("l2", f - f.groupby(u.i).transform("mean")), "top": ("binary", (r > .9).astype("float32")), "up": ("binary", (u.f20 > 0).astype("float32"))}
def fit(X, y, ob, tr, seed): return lgb.train({**P, "objective": ob, "seed": seed}, lgb.Dataset(X.iloc[tr], y.iloc[tr].astype("float32")), 250)
def walk():
    u, X = rows(); Y4 = goals(u); ok = u.f20.notna().to_numpy(); i = u.i.to_numpy(); o = {k: np.full(len(u), np.nan, "float32") for k in Y4}
    for Y in range(2012, 2027):
        a, b = days.searchsorted(pd.Timestamp(Y, 1, 1)), days.searchsorted(pd.Timestamp(Y + 1, 1, 1)); tr = np.flatnonzero(ok & (i < a - 22) & (i % 3 == 0)); te = np.flatnonzero((i >= a) & (i < b)); s = []
        for k, (ob, y) in Y4.items(): o[k][te] = sum(fit(X, y, ob, tr, sd).predict(X.iloc[te], raw_score=True) for sd in range(2)) / 2; g = u.loc[te, ["i", "f20"]].assign(q=o[k][te]).sort_values(["i", "q"], ascending=[True, False]).groupby("i").head(3); s.append(f"{k} {100 * g.f20.mean():.1f}")
        print(Y, "mean of the three best a day:", *s, "| all", round(100 * u.loc[te, "f20"].mean(), 1), flush=True)
    u[["i", "j"]].assign(**o).dropna().to_parquet(D / "ml2_lean.parquet")
def forest(ms):
    """LightGBM trees as plain arrays: feature, cut, left, right, missing_left, value (leaves have feature -1)."""
    T_ = []
    for m in ms:
        for t in m.dump_model()["tree_info"]:
            R = []
            def go(n):
                k = len(R); R.append(None)
                if "leaf_value" in n: R[k] = (-1, 0., k, k, True, n["leaf_value"])
                else: assert n["decision_type"] == "<=" and n["missing_type"] in ("NaN", "None"), n["missing_type"]; l = go(n["left_child"]); r = go(n["right_child"]); R[k] = (n["split_feature"], n["threshold"], l, r, n["default_left"] if n["missing_type"] == "NaN" else 0. <= n["threshold"], 0.)
                return k
            go(t["tree_structure"]); T_.append(R)
    w = max(map(len, T_)); pad = [r + [(-1, 0., 0, 0, True, 0.)] * (w - len(r)) for r in T_]; c = lambda q, d: np.array([[x[q] for x in r] for r in pad], d)
    def deep(r, k=0): return 0 if r[k][0] < 0 else 1 + max(deep(r, r[k][2]), deep(r, r[k][3]))
    return dict(feature=c(0, "int16"), cut=c(1, "float64"), left=c(2, "int16"), right=c(3, "int16"), missing_left=c(4, bool), value=c(5, "float32"), depth=np.array(max(map(deep, T_))), forests=np.array(len(ms)))
def models(Y):
    u, X = rows(); Y4 = goals(u); i = u.i.to_numpy(); a = days.searchsorted(pd.Timestamp(Y, 1, 1)); tr = np.flatnonzero(u.f20.notna().to_numpy() & (i < a - 22) & (i % 3 == 0)); out = {}; te = np.flatnonzero(i >= i.max() - 20); x = X.iloc[te].to_numpy("float64")
    for k, (ob, y) in Y4.items():
        ms = [fit(X, y, ob, tr, sd) for sd in range(2)]; f = forest(ms); real = sum(m.predict(x, raw_score=True) for m in ms) / 2; mine = Q.trees(x, f); print(k, "largest gap between numpy and LightGBM", float(np.abs(real - mine).max()), "spread of the score", float(real.std()).__round__(4)); out |= {f"{k}__{n}": v for n, v in f.items()}
    np.savez_compressed(ME / f"models_{Y}.npz", **out); print("trained on", len(tr), "rows to", days[i[tr].max()].date(), "file", (ME / f"models_{Y}.npz").stat().st_size // 1024, "KB")
if __name__ == "__main__": walk() if sys.argv[1] == "walk" else models(int(sys.argv[2]))
