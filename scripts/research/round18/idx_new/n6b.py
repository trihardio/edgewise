"""N6 follow-up: bear-label cells by year, for the laggard sorts and the defensive sorts, and by sector. Design 2005-2019."""
import sys, pathlib, json
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "round17/idx"))
from lib import *
T = pd.read_csv("out/n6_bear_map.csv"); d = T[(T.reg == "bear") & (T.tier == "liq")]
print(d[d.fact.isin(["beta", "vol60", "vol250", "dy", "downday", "val20", "ma200", "max21"])].to_string(index=False))
m = load(); f = feats(m); Cf, idx, X = m["Cf"], m["Cf"].index, m["X"]
bear = (X < X.rolling(200).mean()) & (X.rolling(50).mean() < X.rolling(200).mean())
days = np.where(idx >= "2005-01-01")[0][::5]; u = m["liq"]
f["downday"] = m["ret"].where(X.pct_change() < X.pct_change().rolling(250).quantile(.2), axis=0).rolling(250, min_periods=30).mean()
sec = pd.Series({k[4:]: v.get("sector") for k, v in json.load(open(W1 / "cache/meta.json")).items()}); print(list(Cf.columns[:3]))
sec.index = [next((c for c in (k, k + ".JK", "IDX:" + k) if c in Cf.columns), k) for k in sec.index]
for h in (20, 60):
    y = (100 * (Cf.shift(-1 - h) / Cf.shift(-1) - 1)).where(u).iloc[days]; y = y[bear.iloc[days].to_numpy()]; y = y[y.notna().sum(axis=1) >= 15]
    c = {"all": y.mean(axis=1), "n": y.notna().sum(axis=1)}
    for n, s in (("ma200", 0), ("resmom", 0), ("beta", 0), ("vol60", 0), ("dy", 1), ("downday", 1)):
        r = f[n].reindex(y.index).where(y.notna()).rank(axis=1, pct=True); c[f"{n}{'^' if s else '_'}"] = y.where(r > .8 if s else r <= .2).mean(axis=1)
    c = pd.DataFrame(c); g = c.groupby(c.index.year); print("h", h); print(g.mean().round(1).assign(dates=g.size()).to_string())
    S = y.T.groupby(sec.reindex(y.columns)).mean().T; o = odd(S.index)
    print(pd.DataFrame({"odd": S[o].mean(), "even": S[~o].mean(), "ex2009": S[S.index.year != 2009].mean()}).round(1).T.to_string())
