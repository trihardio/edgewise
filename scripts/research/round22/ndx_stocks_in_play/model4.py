"""Boosted trees (gbdt.c) on the same facts, walk-forward by year; target = open-to-close in ATR units minus that day's average. Scores with the real gap (`gu`) and with the 09:27-noise gap (`gun`). -> data/pred4.parquet"""
import ctypes, numpy as np, pandas as pd, time
import model2 as M
D = M.D; lib = ctypes.CDLL(str(D / "gbdt.dylib")); P = lambda a, t: a.ctypes.data_as(ctypes.POINTER(t)); F = M.F + ["news", "erl", "dow", "dom"]; B = 64; rng = np.random.default_rng(7)
CFG = dict(T=300, D=5, lr=.04, lam=3000., minc=3000, rs=.3, cs=10)
def bins(x, E):
    x = x.assign(news=np.where(x.er, 2, np.where(x.k8 > 0, 1, 0)), dow=x.d.dt.day_of_week, dom=x.d.dt.day); o = np.empty((len(x), len(F)), np.uint8)
    for j, f in enumerate(F): v = x[f].values.astype("float64"); b = np.searchsorted(E[f], v) + 1; b[~np.isfinite(v)] = 0; o[:, j] = b
    return o
def fit(X, y, Z, seed=1, **c):
    c = {**CFG, **c}; out = np.empty(len(Z), np.float32); lib.fit(P(X, ctypes.c_ubyte), P(y, ctypes.c_float), ctypes.c_long(len(X)), X.shape[1], B, c["T"], c["D"], ctypes.c_float(c["lr"]), ctypes.c_float(c["lam"]), ctypes.c_long(c["minc"]), ctypes.c_float(c["rs"]), c["cs"], P(Z, ctypes.c_ubyte), ctypes.c_long(len(Z)), P(out, ctypes.c_float), seed); return out
if __name__ == "__main__":
    e = pd.concat([M.load(y)[M.F] for y in (2010, 2011, 2012)]); E = {f: np.unique(np.nanquantile(e[f], np.linspace(.005, .995, B - 3))) for f in M.F}; del e; E |= {"news": [.5, 1.5], "erl": [.5, 1.5, 2.5], "dow": [.5, 1.5, 2.5, 3.5], "dom": list(np.arange(1.5, 31))}
    XX, YY, out = [], [], []
    for y in range(2010, 2027):
        t = time.time(); x = M.load(y); u = np.clip(x.oc.values / np.clip(x.atr.values, .005, .5), -3, 3); u = (u - pd.Series(u).groupby(x.d.values).transform("mean").values).astype(np.float32); X = bins(x, E)
        if y >= 2013:
            n = x.copy(); n["xg"] = x.xg - rng.normal(0, 1, len(x)) * .11 * x.atr; n["ga"] = n.xg / n.atr; Z = np.concatenate([X, bins(n, E)]); p = fit(np.concatenate(XX), np.concatenate(YY), Z); x["gu"], x["gun"] = p[: len(x)], p[len(x):]; out.append(x[["sym", "d", "gu", "gun"]]); print(y, round(time.time() - t), "s, corr", np.corrcoef(p[: len(x)], u)[0, 1].round(4), flush=True)
        XX.append(X); YY.append(u)
    o = pd.concat(out); o.to_parquet(D / "pred4.parquet")
    a = pd.read_parquet(D / "pred3.parquet").merge(o, on=["sym", "d"]); a["mix"] = a.groupby("d").pun.rank(pct=True) + a.groupby("d").gun.rank(pct=True)
    for mn in (5e7, 1e8, 3e8):
        v = a[a.adv >= mn]; s = v[~(v.plow <= -.10)]
        for m in ("pun", "gun", "mix"):
            for k in (5, 10): S = -s[s.groupby("d")[m].rank(method="first") <= k].groupby("d").oc.mean(); L = v[v.groupby("d")[m].rank(method="first", ascending=False) <= k].groupby("d").oc.mean(); f = lambda z: f"{z.mean() * 1e4:5.1f}/{z.mean() / z.std() * 252 ** .5:4.2f}"; print(f"{mn:.0e} {m} {k} short {f(S)} long {f(L)} both {f(S + L)} yrs", " ".join(f"{q * 1e4:.0f}" for q in (S + L).groupby(S.index.year).mean()))
