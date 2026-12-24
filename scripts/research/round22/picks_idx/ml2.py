"""Four learned scores with different goals, refitted each January on finished results only: place in the day, extra return over the day, chance to be in the day's best tenth, chance to beat costs. -> data/ml2.parquet
   ml2.py lite  = without the neural and Vote Book scores among the facts (is there anything beyond them?)."""
import warnings; warnings.filterwarnings("ignore")
from base import *
sys.path.insert(0, str(RES / "round19/ml_crypto/data/pylib")); import lightgbm as lgb
lite = len(sys.argv) > 1; u = pd.read_parquet(D / "uni.parquet"); u = u[u.year >= 2010].reset_index(drop=True); days = pd.DatetimeIndex(np.load(D / "days.npy")); T = len(days); N = len(np.load(D / "names.npy"))
# more facts: slower strength, distance from the low, noise of the trend, volume trend, gaps, all known at the close
C = pd.DataFrame(np.load(D / "C.npy").T); R = pd.DataFrame(np.load(D / "R.npy").T); V = pd.DataFrame(np.load(D / "V.npy").T).fillna(0); cf = C.ffill(limit=20); lr = np.log(cf / cf.shift(1)); val = (R * V).fillna(0); i, j = u.i.to_numpy(), u.j.to_numpy(); add = {}
for n in (60, 120, 252): add[f"m{n}"] = cf / cf.shift(n) - 1
add["low"] = cf / cf.rolling(250, min_periods=120).min() - 1; add["eff60"] = (np.log(cf / cf.shift(60)).abs() / lr.abs().rolling(60).sum()); add["vt"] = val.rolling(20).mean() / val.rolling(120, min_periods=60).mean(); add["up20"] = (lr > 0).rolling(20).mean(); add["max20"] = lr.rolling(20).max(); add["ma200"] = cf / cf.rolling(200).mean() - 1; add["still"] = (V <= 0).rolling(60).mean(); add["age"] = C.notna().cumsum()
for k, a in add.items(): u[k] = a.to_numpy("float32")[i, j]
del C, R, V, cf, lr, val, add
FE = ["calmstr", "r20", "r5", "r1", "high", "atr", "rvol", "v20", "stretch", "foreign", "rep", "score", "share", "fired", "agree", "ban", "badrep", "m60", "m120", "m252", "low", "eff60", "vt", "up20", "max20", "ma200", "still", "age", "breadth", "x20", "regime"] + ([] if lite else ["neural", "vote"])
X = u[FE].astype("float32"); f = u.f20.clip(-.4, .8); ex = f - f.groupby(u.i).transform("mean"); rk = u.groupby("i").f20.rank(pct=True); ok = u.f20.notna().to_numpy()
Y4 = {"rank": ("l2", rk), "ret": ("l2", ex), "top": ("binary", (rk > .9).astype("float32")), "up": ("binary", (u.f20 > 0).astype("float32"))}; P = dict(learning_rate=.03, num_leaves=15, min_data_in_leaf=1000, feature_fraction=.5, bagging_fraction=.6, bagging_freq=1, lambda_l2=30., verbose=-1, num_threads=4, max_bin=63)
o = {k: np.full(len(u), np.nan, "float32") for k in Y4}
for Y in range(2012, 2027):
    a, b = days.searchsorted(pd.Timestamp(Y, 1, 1)), days.searchsorted(pd.Timestamp(Y + 1, 1, 1)); tr = np.flatnonzero(ok & (i < a - 22) & (i % 3 == 0)); te = np.flatnonzero((i >= a) & (i < b)); s = []
    for k, (ob, y) in Y4.items():
        q = 0.
        for sd in range(2): q = q + lgb.train({**P, "objective": ob, "seed": sd}, lgb.Dataset(X.iloc[tr], y.iloc[tr].astype("float32")), 250).predict(X.iloc[te]) / 2
        o[k][te] = q; g = u.loc[te, ["i", "f20"]].assign(q=q); t = g.sort_values(["i", "q"], ascending=[True, False]).groupby("i").head(3); s.append(f"{k} {100 * t.f20.mean():.1f}")
    print(Y, "mean of the three best a day:", *s, "| all", round(100 * u.loc[te, "f20"].mean(), 1), flush=True)
u[["i", "j"]].assign(**o).dropna().to_parquet(D / ("ml2_lite.parquet" if lite else "ml2.parquet"))
