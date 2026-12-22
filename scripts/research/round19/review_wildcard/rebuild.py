"""Independent rebuild of Discount Snapback from its description. Features and forecasts -> pred.pkl"""
import sys, warnings
from load import *
sys.path.append(str(H.parent / "ml_crypto" / "data" / "pylib"))   # LightGBM is not in the project venv
import lightgbm as lgb
warnings.filterwarnings("ignore")

def features(d):
    c, n, adj, v = d["close"], d["nav"], d["adj"], d["volume"]
    disc = (c / n - 1).where(lambda x: x.abs() < .45)
    r = adj.pct_change(fill_method=None)
    # NAV total return: raw NAV change plus the price-side dividend that leaves the NAV on the same ex-date
    navr = ((n + d["div"].fillna(0)) / n.shift() - 1).clip(-.3, .3)
    F = {}
    for w in (60, 250):
        m = disc.rolling(w, min_periods=w // 2).mean(); s = disc.rolling(w, min_periods=w // 2).std()
        F[f"gap{w}"] = disc - m; F[f"z{w}"] = (disc - m) / s.clip(lower=.002)
    F["disc"] = disc; F["dd1"] = disc.diff(); F["dd5"] = disc.diff(5)
    F["pr5"] = adj.pct_change(5, fill_method=None); 
    ln = np.log1p(navr)
    F["nr60"] = ln.rolling(60, min_periods=50).sum(); F["nr5"] = ln.rolling(5, min_periods=4).sum()
    F["vs"] = np.log((v.rolling(5).mean() + 1) / (v.rolling(60).mean() + 1))
    F["vol"] = r.rolling(60, min_periods=40).std()
    F["hi"] = adj / adj.rolling(250, min_periods=120).max() - 1
    F["hidec"] = F["hi"].mul((adj.index.month == 12).astype(float), axis=0)
    # discount against the 10 closest funds by trailing 250d NAV return correlation, re-picked monthly
    pd_disc = {w: disc - disc.rolling(w, min_periods=w // 2).mean() for w in (20, 60, 250)}
    out = {w: pd.DataFrame(np.nan, disc.index, disc.columns) for w in (20, 60, 250)}
    me = pd.Series(range(len(disc)), disc.index).groupby(disc.index.to_period("M")).last().tolist()
    for a, b in zip(me, me[1:] + [len(disc) - 1]):
        if a < 120 or b <= a: continue
        C = navr.iloc[max(0, a - 249):a + 1].corr(min_periods=100).to_numpy().copy()
        np.fill_diagonal(C, np.nan)
        C[np.isnan(C)] = -9
        nb = np.argsort(-C, axis=1)[:, :10]; ok = np.take_along_axis(C, nb, 1) > -9
        for w in out:
            G = pd_disc[w].iloc[a + 1:b + 1].to_numpy()
            P = np.where(ok[None], G[:, nb], np.nan)
            out[w].iloc[a + 1:b + 1] = G - np.nanmean(P, axis=2)
    for w in out: F[f"peer{w}"] = out[w]
    tv = (c * v).rolling(60, min_periods=40).median()
    elig = disc.notna() & (tv > 5e5) & (disc.notna().rolling(250, min_periods=1).sum() >= 120)
    # Abdi-Ranaldo (2017) spread on two-day pairs, 250d average, floor one cent, cap 2%
    h, l, lc = np.log(d["high"]), np.log(d["low"]), np.log(c)
    eta = (h + l) / 2
    s2 = 4 * (lc - eta) * (lc - eta.shift(-1))
    spr = np.sqrt(s2.shift(1).clip(lower=0)).rolling(250, min_periods=60).mean()
    spr = np.maximum(spr, .01 / c).clip(upper=.02)
    cost = .0005 + spr / 2
    return F, elig, cost, r, disc

def stack(F, elig):
    X = {}
    for k, x in F.items():
        x = x.where(elig)
        X[k + "_r"] = (x.rank(axis=1, pct=True) - .5).to_numpy("float32")[elig.to_numpy()]
        dm = x.sub(x.mean(axis=1), axis=0); s = float(np.nanstd(dm.to_numpy()))
        X[k + "_d"] = dm.clip(-5 * s, 5 * s).to_numpy("float32")[elig.to_numpy()]   # full-sample scale only used to clip outliers
    return pd.DataFrame(X)

if __name__ == "__main__":
    d = load(); F, elig, cost, r, disc = features(d)
    X = stack(F, elig); X = X.fillna(0)
    ii, jj = np.nonzero(elig.to_numpy()); dates = elig.index
    adj = d["adj"].ffill()
    P = {k: np.full(elig.shape, np.nan) for k in ("lin5", "lin10", "lgb5", "lgb10")}
    yr = dates.year.to_numpy()[ii]
    for H_ in (5, 10):
        fut = (adj.shift(-1 - H_) / adj.shift(-1) - 1).clip(-.3, .3)   # enter at close t+1
        ex = fut.sub(fut.where(elig).mean(axis=1), axis=0).to_numpy()[ii, jj]
        for y in range(2001, 2027):
            first = np.searchsorted(dates, pd.Timestamp(y, 1, 1))
            tr = (ii + 1 + H_ < first) & np.isfinite(ex)     # label finished before 1 January
            te = yr == y
            if tr.sum() < 3000: continue
            A = X[tr]; mu, sd = A.mean(), A.std() + 1e-9
            Z = ((A - mu) / sd).to_numpy("float64"); t = ex[tr]; k = 100.0 * len(Z) / 1e3
            w = np.linalg.solve(Z.T @ Z + k * np.eye(Z.shape[1]), Z.T @ (t - t.mean()))
            P[f"lin{H_}"][ii[te], jj[te]] = ((X[te] - mu) / sd).to_numpy() @ w
            g = lgb.train(dict(objective="l2", learning_rate=.03, num_leaves=15, min_data_in_leaf=500, bagging_fraction=.7, bagging_freq=1,
                               feature_fraction=.6, lambda_l2=10, num_threads=2, verbose=-1, seed=0), lgb.Dataset(A, t), 200)
            P[f"lgb{H_}"][ii[te], jj[te]] = g.predict(X[te])
            print(H_, y, int(tr.sum()), int(te.sum()), flush=True)
    P = {k: pd.DataFrame(v, dates, elig.columns) for k, v in P.items()}
    P["mix"] = (P["lin5"] + P["lin10"] + P["lgb5"] + P["lgb10"]) / 4
    pd.to_pickle(dict(P=P, elig=elig, cost=cost, r=r, disc=disc), H / "data" / "pred.pkl")
