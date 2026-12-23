"""About 70 plain daily books on the perp panel, each split by the known-before state 'coins move as one' (90-day average correlation,
percentile of its own last two years). Looks for what earns when the nine books do not. Net of cost and funding, drift trades charged."""
import importlib.util, numpy as np, pandas as pd
from lib import *
sp = importlib.util.spec_from_file_location("fl", R19 / "flowbook/lib.py"); fl = importlib.util.module_from_spec(sp); sp.loader.exec_module(fl)
P = fl.Panel(); B = "binance:BTCUSDT"; r = P.c.pct_change(fill_method=None); F = pd.read_parquet(D / "facts.parquet")
hi = F.corr90.rolling(730, min_periods=180).rank(pct=True); hi.index = P.idx
u = P.uni(100); mk = r.where(P.uni(80)).mean(axis=1); b60 = r.rolling(60, min_periods=30).cov(mk).div(mk.rolling(60, min_periods=30).var(), axis=0).clip(0, 3)
res = r - b60.shift(1).mul(mk, axis=0); rv = P.vol; S = {}
sm = lambda x, n: x.rolling(n, min_periods=max(1, n * 2 // 3)).sum()
for n in (1, 2, 3, 5, 7): S[f"rev{n}"] = (-sm(r, n) / rv, 1 if n < 3 else 2 if n < 7 else 3); S[f"resrev{n}"] = (-sm(res, n) / rv, 1 if n < 3 else 2 if n < 7 else 3)
for n in (14, 30, 60, 90): S[f"mom{n}"] = (sm(r, n), 7); S[f"resmom{n}"] = (sm(res, n) / rv, 7)
S["lowbeta"] = (-b60, 14); S["lowvol"] = (-rv, 14); S["max30"] = (-r.rolling(30, min_periods=20).max(), 7); S["size"] = (P.med, 14); S["small"] = (-P.med, 14)
S["carry3"] = (-P.fund.rolling(3).mean(), 3); S["carry14"] = (-P.fund.rolling(14).mean(), 7); S["taker7"] = (P.taker.rolling(7).mean(), 7); S["taker1"] = (P.taker, 2)
S["volshock"] = (P.qv.rolling(3).mean() / P.med, 3); S["illiq"] = ((r.abs() / P.qv).rolling(30, min_periods=20).mean(), 14); S["high90"] = (P.c / P.h.rolling(90, min_periods=45).max(), 7)
S["skew"] = (-r.rolling(30, min_periods=20).skew(), 7); S["co_skew"] = (-(r.mul(mk ** 2, axis=0)).rolling(60, min_periods=40).mean() / rv, 14); S["dcorr"] = (r.rolling(30, min_periods=20).corr(mk), 7); S["age"] = (P.age, 14)
S["taker_res"] = (P.taker.rolling(3).mean().rank(axis=1, pct=True) - r.rolling(3).sum().rank(axis=1, pct=True), 3)
X = {}
for k, (s, H) in S.items():
    T = fl.hold(fl.fifths(P, s.where(u).replace([np.inf, -np.inf], np.nan)), H); bt = (T * b60).sum(axis=1); T2 = T.copy(); T2[B] = T2[B] - bt.fillna(0)   # Bitcoin leg takes the market out
    X[k] = fl.pnl(P, T2)
mt = pd.DataFrame(0., P.idx, P.cols)
def market(sig, nm):
    for leg, cols in (("btc", [B]), ("alt", None)):
        T = mt.copy()
        if cols: T[B] = sig
        else: w = P.uni(40).astype(float).drop(columns=[B]); w = w.div(w.sum(axis=1), axis=0).fillna(0).rolling(7).mean(); T[w.columns] = w.mul(sig, axis=0)
        X[f"{leg}:{nm}"] = fl.pnl(P, T.fillna(0))
c = P.c[B]; v = (.4 / (r[B].rolling(30).std() * 365 ** .5)).clip(upper=1.5)
for n in (10, 20, 50, 100): market(v * np.sign(c / c.shift(n) - 1), f"trend{n}"); market(v * (c > c.shift(n)), f"long{n}")
for n in (1, 2, 3, 5): market(-v * np.sign(c / c.shift(n) - 1), f"rev{n}")
z = mk / mk.rolling(60).std(); market(v * (z < -1.5).astype(float).rolling(3).max(), "buydrop"); market(-v * (z > 1.5).astype(float).rolling(3).max(), "sellpop")
market(v, "hold"); T = mt.copy(); w = P.uni(40).astype(float).drop(columns=[B]); w = w.div(w.sum(axis=1), axis=0).fillna(0).rolling(7).mean(); T[w.columns] = w; bt = (T * b60).sum(axis=1); T[B] = -bt.fillna(0); X["alt-btc hold"] = fl.pnl(P, T); 
ab = (1 + X["alt-btc hold"]).cumprod()
for n in (10, 30, 60): X[f"alt-btc trend{n}"] = fl.pnl(P, T.mul(np.sign(ab / ab.shift(n) - 1).fillna(0), axis=0))
X = pd.DataFrame(X); X.index = X.index.tz_localize(None).normalize(); hi.index = X.index; X.to_parquet(D / "zoo1.parquet"); st = hi.shift(1)
for k in X: log("zoo1", k, X[k]["2020-09":], True)
print("days with state > 2/3 by year", (st > 2 / 3).groupby(st.index.year).sum().to_dict())
def tab(s): g = X[s]["2020-09":]; return pd.Series({(k): g[k].mean() / g[k].std() * 365 ** .5 for k in X})
s1, s2 = (st > 2 / 3), (st < 1 / 3); e = X.index < "2024"
o = pd.DataFrame({"hi_to23": tab(s1 & e), "hi_24on": tab(s1 & ~e), "lo_to23": tab(s2 & e), "lo_24on": tab(s2 & ~e), "all": tab(s1 | True)}).round(2)
o["hi_yr%"] = (X[s1].mean() * 36500).round(0); m = pd.read_csv(D / "mix_base.csv", index_col=0, parse_dates=True).ret; o["corr_mix"] = X.corrwith(m).round(2)
print(o.sort_values("hi_to23", ascending=False).to_string())
