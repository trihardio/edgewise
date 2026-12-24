"""Blind rebuild, step 2: four LightGBM scores, refitted each January on rows whose 20-session result had ended. Usage: b2.py seed"""
import sys, pathlib, numpy as np, pandas as pd
ME = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(ME.parents[1] / "round19/ml_crypto/data/pylib")); import lightgbm as lgb
seed = int(sys.argv[1]); d = pd.read_parquet(ME / "data/rows.parquet"); days = pd.DatetimeIndex(np.load(ME / "data/base.npz")["days"]); X = d.iloc[:, 2:26].to_numpy("float32"); i = d.i.to_numpy(); y = d.y.to_numpy()
g = pd.Series(y).groupby(i); pl = g.rank(pct=True).to_numpy(); extra = np.clip(y - g.transform("mean").to_numpy(), -.5, .5); goals = dict(place=("regression", pl), extra=("regression", extra), top=("binary", (pl > .9) * 1.), win=("binary", (y > .02) * 1.))
P = np.full((len(d), 4), np.nan, "float32")
for Y in range(2012, 2027):
    a, b = days.searchsorted([pd.Timestamp(Y, 1, 1), pd.Timestamp(Y + 1, 1, 1)]); tr = np.isfinite(y) & (i + 21 < a) & (i % 3 == seed % 3); te = (i >= a) & (i < b)
    for k, (o, t) in enumerate(goals.values()):
        m = lgb.train(dict(objective=o, learning_rate=.03, num_leaves=15, min_data_in_leaf=1000, feature_fraction=.5, bagging_fraction=.7, bagging_freq=1, lambda_l2=10, seed=seed, num_threads=2, verbose=-1), lgb.Dataset(X[tr], t[tr]), 200); P[te, k] = m.predict(X[te])
    q = te & np.isfinite(y); print(Y, tr.sum(), "daily rank corr", [round(pd.DataFrame(dict(i=i[q], p=P[q, k], y=pl[q])).groupby("i").apply(lambda x: x.p.corr(x.y, method="spearman"), include_groups=False).mean(), 3) for k in range(4)], flush=True)
np.save(ME / f"data/lgb_{seed}.npy", P)
