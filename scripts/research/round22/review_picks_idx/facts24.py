"""The lab's list of 24 facts, rebuilt by my own code on my panel; four forests refitted each January with my own seeds and rows. Usage: facts24.py facts | fit seed"""
import sys, glob; from sim import *; import b3
ME_ = ME; sys.path.insert(0, str(ME.parents[1] / "round19/ml_crypto/data/pylib")); F = pd.DataFrame
if sys.argv[1] == "facts":
    MR = b3.V; z = np.load(MR / "panel.npz"); C, H, R, val, X = (z[k] for k in ("C", "H", "R", "val", "X")); days = b3.days; T, N = C.shape; nm = z["names"].astype(str)
    cf = F(C).ffill(limit=20); med = F(val).rolling(20).median(); liq = np.isfinite(C) & (med.to_numpy() >= 1e9) & (R >= 60); i, j = np.nonzero(liq & np.asarray(days.year >= 2010)[:, None]); o = {}
    pct = lambda f: F(np.where(liq, f, np.nan)).rank(axis=1, pct=True); put = lambda n, f: o.__setitem__(n, np.asarray(f, "float32")[i, j]); r1 = cf / cf.shift(1) - 1; lr = np.log1p(r1)
    put("calmstr", pct((cf / cf.shift(252) - 1) / r1.rolling(250, min_periods=200).std())); put("r20", pct(cf / cf.shift(20) - 1)); put("r5", pct(cf / cf.shift(5) - 1)); put("r1", r1); put("high", cf / F(H).rolling(250, min_periods=120).max()); put("atr", r1.abs().rolling(20).mean())
    vol = F(np.where(np.isfinite(C), val / np.where(R > 0, R, 1), 0)); put("rvol", vol / vol.rolling(20).mean().shift(1)); put("v20", med); put("stretch", cf / cf.rolling(50).mean() - 1)
    for n in (60, 120, 252): put(f"m{n}", cf / cf.shift(n) - 1)
    put("low", cf / cf.rolling(250, min_periods=120).min() - 1); put("eff60", np.log(cf / cf.shift(60)).abs() / lr.abs().rolling(60).sum()); v = F(val); put("vt", v.rolling(20).mean() / v.rolling(120, min_periods=60).mean()); put("up20", (lr > 0).astype(float).rolling(20).mean()); put("max20", lr.rolling(20).max())
    put("ma200", cf / cf.rolling(200).mean() - 1); put("still", (vol <= 0).astype(float).rolling(60).mean()); put("old", (F(C).notna().cumsum() >= 750).astype(float)); del v, vol
    q = pd.read_parquet(D / "rows.parquet", columns=["i", "j", "net"]) if False else None
    ex = []
    RES = ME.parents[1]
    for f in sorted(glob.glob(str(RES / "round18/idx_new/cache/ss_2*.parquet"))) + [str(RES.parents[1] / "data/cache/brief/idx_official.parquet")]:
        e = pd.read_parquet(f, columns=["date", "code", "fbuy", "fsell", "close", "value"]); e["date"] = pd.to_datetime(e.date).astype("datetime64[ns]"); e["net"] = ((e.fbuy - e.fsell) * e.close).astype("float32"); e["code"] = e.code.astype(str); ex.append(e[["date", "code", "net", "value"]])
    ex = pd.concat(ex).drop_duplicates(["date", "code"], keep="last"); g = lambda c: ex.pivot(index="date", columns="code", values=c).reindex(index=days.astype("datetime64[ns]"), columns=nm); s = lambda x: x.rolling(20, min_periods=15).sum(); put("foreign", s(g("net")) / s(g("value"))); del ex
    m = cf.rolling(50, min_periods=50).mean(); k = m.notna() & cf.notna(); br = ((cf > m) & k).sum(axis=1) / k.sum(axis=1); x = pd.Series(X); s5, s2 = x.rolling(50).mean(), x.rolling(200).mean()
    for n, y in (("breadth", br), ("x20", x / x.shift(20) - 1), ("regime", ((x > s2) & (s5 > s2)).astype(float) - ((x < s2) & (s5 < s2)).astype(float))): o[n] = y.to_numpy("float32")[i]
    f20 = np.load(D / "f20.npy"); o = F(o); assert o.shape[1] == 24, o.shape; o.insert(0, "i", i.astype("int32")); o.insert(1, "j", j.astype("int16")); o["net"] = f20[i, j]; o.to_parquet(D / "rows24.parquet"); np.save(D / "liq24.npy", liq); print(o.shape, "nan share", o.isna().mean().round(3).to_dict())
else:
    import lightgbm as lgb; seed = int(sys.argv[2]); d = pd.read_parquet(D / "rows24.parquet"); days = b3.days; c = [k for k in d if k not in ("i", "j", "net")]; X = d[c].to_numpy("float32"); i = d.i.to_numpy(); y = d.net.to_numpy(); ok = np.isfinite(y); g = pd.Series(y).groupby(i); r = g.rank(pct=True).to_numpy(); cl = np.clip(y, -.4, .8); ext = cl - pd.Series(cl).groupby(i).transform("mean").to_numpy()
    P = np.full((len(d), 4), np.nan, "float32")
    for Y in range(2012, 2027):
        a, b = days.searchsorted([pd.Timestamp(Y, 1, 1), pd.Timestamp(Y + 1, 1, 1)]); tr = ok & (i < a - 22) & (i % 3 == seed % 3); te = (i >= a) & (i < b)
        for k, (ob, t) in enumerate((("l2", ext), ("binary", (r > .9) * 1.), ("l2", r), ("binary", (y > 0) * 1.))):
            P[te, k] = sum(lgb.train(dict(objective=ob, learning_rate=.03, num_leaves=15, min_data_in_leaf=1000, feature_fraction=.5, bagging_fraction=.6, bagging_freq=1, lambda_l2=30., verbose=-1, num_threads=2, max_bin=63, seed=seed * 100 + s), lgb.Dataset(X[tr], t[tr]), 250).predict(X[te], raw_score=True) for s in range(2)) / 2
        print(Y, tr.sum(), flush=True)
    np.save(D / f"p24_{seed}.npy", P)
