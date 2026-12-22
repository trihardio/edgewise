"""Own facts and labels. One row per tradable stock and session. Facts use data up to that close only; each is a day percentile less 0.5."""
import pathlib, json, sys
import numpy as np, pandas as pd
ME = pathlib.Path(__file__).resolve().parent
z = np.load(ME / "data/panel.npz"); days = pd.DatetimeIndex(z["days"]); names = z["names"]
end = np.searchsorted(days, pd.Timestamp("2026-12-22")); days = days[:end]                    # stop at 21 Dec
g = lambda k: z[k][:end]
C0, O, R, val, Dv, X = g("C"), g("O"), g("R"), g("val"), g("D"), g("X"); T = len(days)
tr = np.isfinite(C0); C = pd.DataFrame(C0).ffill(); H = pd.DataFrame(g("H")).fillna(C); L = pd.DataFrame(g("L")).fillna(C)
lc = np.log(C); r = lc.diff(); V = pd.DataFrame(val); hist = pd.DataFrame(tr).cumsum()
v20 = V.rolling(20).mean(); live = pd.DataFrame(tr, dtype=np.float32).rolling(20).mean()
U = (tr & (v20 >= 1e9) & (pd.DataFrame(R).ffill() >= 60) & (live >= .9) & (hist >= 60)).to_numpy()
rr = lambda n, m=None: r.rolling(n, min_periods=m or max(5, n // 2))
tru = np.maximum(H, C.shift(1)) - np.minimum(L, C.shift(1)); atr = tru.ewm(alpha=1 / 22, min_periods=10).mean()
mk = pd.Series(np.nanmean(np.where(U, r, np.nan), axis=1)).fillna(0)
F = {}
for n in (5, 10, 20, 40, 60, 120, 180, 252): F[f"mom{n}"] = lc - lc.shift(n)
F["mom252x21"] = lc.shift(21) - lc.shift(252); F["mom120x21"] = lc.shift(21) - lc.shift(120)
for n in (20, 60, 120, 250, 500): F[f"hi{n}"] = lc - np.log(H.rolling(n, min_periods=min(n, 60) if n > 20 else 10).max())
for n in (60, 250): F[f"lo{n}"] = lc - np.log(L.rolling(n, min_periods=40).min())
for n in (10, 20, 50, 100, 200): F[f"sma{n}"] = lc - np.log(C.rolling(n, min_periods=n // 2).mean())
F["slope50"] = np.log(C.rolling(50, min_periods=25).mean()).diff(20); F["slope200"] = np.log(C.rolling(200, min_periods=100).mean()).diff(40)
for n in (10, 20, 60, 120, 250): F[f"vol{n}"] = rr(n).std()
F["strength"] = (np.exp(F["mom252"]) - 1) / F["vol250"]; F["sharpe60"] = F["mom60"] / F["vol60"]; F["sharpe120"] = F["mom120"] / F["vol120"]
F["down60"] = r.clip(upper=0).rolling(60, min_periods=30).std(); F["skew60"] = rr(60).skew(); F["max20"] = rr(20).max(); F["min20"] = rr(20).min()
for n in (20, 60, 120): F[f"up{n}"] = (r > 0).astype(np.float32).rolling(n, min_periods=n // 2).mean()
F["value20"] = v20; F["value120"] = V.rolling(120, min_periods=60).mean(); F["vr5_60"] = V.rolling(5).mean() / V.rolling(60, min_periods=30).mean()
F["vr20_120"] = v20 / F["value120"]; F["vr20_250"] = v20 / V.rolling(250, min_periods=120).mean()
F["amihud"] = (r.abs() / V.where(V > 0)).rolling(20, min_periods=10).mean(); F["atrp"] = atr / C; F["loc"] = (C - L) / (H - L).where(H > L)
F["price"] = pd.DataFrame(R).ffill(); F["age"] = hist; F["dy"] = pd.DataFrame(Dv).rolling(250, min_periods=1).sum()
b = rr(120).cov(mk).div(mk.rolling(120).var(), axis=0); F["beta"] = b; F["resmom"] = F["mom120"] - b.mul(mk.rolling(120).sum(), axis=0)
i, j = np.nonzero(U); keep = i >= 60; i, j = i[keep], j[keep]; print(len(F), "facts", len(i), "rows")
Uf = np.where(U, 1.0, np.nan)
M = np.zeros((len(i), len(F)), np.float32)
for k, (n, f) in enumerate(F.items()):
    p = (pd.DataFrame(np.asarray(f, np.float64) * Uf).replace([np.inf, -np.inf], np.nan).rank(axis=1, pct=True) - .5).to_numpy(np.float32); M[:, k] = np.nan_to_num(p[i, j])
sg = F["strength"].to_numpy(np.float32)[i, j]
# market facts, known at the close
A = lambda n: (C > C.rolling(n, min_periods=n // 2).mean()).to_numpy(); act = pd.DataFrame(tr).rolling(20, min_periods=1).max().to_numpy() > 0
br = lambda n: np.where(act, A(n), 0).sum(1) / np.maximum(act.sum(1), 1)
br50 = br(50); lx = pd.Series(np.log(X)); ew = mk.cumsum()
G = pd.DataFrame(dict(b50=br50, b200=br(200), x20=lx.diff(20), x60=lx.diff(60), x250=lx.diff(250), xv=lx.diff().rolling(60).std() * 16, e20=ew.diff(20), e60=ew.diff(60), e250=ew.diff(250), disp=pd.Series(np.nanstd(np.where(U, r, np.nan), axis=1)).rolling(20).mean() * 16)).fillna(0).to_numpy(np.float32)
G = np.clip((G - np.array([.5, .5] + [0] * 8)) * np.array([2, 2, 5, 3, 1.5, 3, 5, 3, 1.5, 1]), -3, 3).astype(np.float32)
# labels: entry at the next open; end = the session whose close (or open) ends the label
On = pd.DataFrame(O).fillna(C).to_numpy(); c = C.to_numpy(); e = np.where(i + 1 < T, On[np.minimum(i + 1, T - 1), j], np.nan)
Y = {}; E = {}
for n in (20, 60, 120):
    ok = i + n < T; Y[f"x{n}"] = np.where(ok, np.log(c[np.minimum(i + n, T - 1), j] / e), np.nan); E[f"x{n}"] = np.where(ok, i + n, 10**6)
out = (c < C.rolling(22, min_periods=10).max().to_numpy() - 3 * atr.to_numpy()) | (c < C.rolling(100, min_periods=50).mean().to_numpy())
nx = np.full((T + 1, c.shape[1]), 10**6, int)
for t in range(T - 1, -1, -1): nx[t] = np.where(out[t], t, nx[t + 1])
x = nx[np.minimum(i + 1, T), j]; ok = x + 1 < T; Y["tr"] = np.where(ok, np.log(On[np.minimum(x + 1, T - 1), j] / e), np.nan); E["tr"] = np.where(ok, x + 1, 10**6)
for k in Y:
    s = pd.Series(np.where(np.isfinite(Y[k]), Y[k], np.nan)); Y[k] = (s - s.groupby(i).transform("mean")).clip(-.5, 1.2).to_numpy(np.float32)
np.savez(ME / "data/facts.npz", M=M, G=G, i=i.astype(np.int32), j=j.astype(np.int16), sg=sg, br50=br50.astype(np.float32), names=np.array(list(F)), **{"y_" + k: v for k, v in Y.items()}, **{"e_" + k: v.astype(np.int32) for k, v in E.items()})
print({k: (round(float(np.nanmean(v)), 4), round(float(np.nanstd(v)), 3)) for k, v in Y.items()}); print("breadth now", br50[-3:])
