"""Whale lean, step 2. Is it only momentum, funding or coin size in disguise? Which half earns? Rolling proof over a wider set, costs, delay, luck."""
import itertools

import numpy as np
import pandas as pd

from b1_whale import A, Fx, P, R, V as V1, fd, mask, nm, o, p7, q, sh
from ev import D, H
from stats import log, st, yr

rk = lambda x: x.rank(axis=1, pct=True) - .5
v = q.groupby(q.index.normalize()).sum().reindex(P.index).reindex(columns=[nm[s] for s in mask]).set_axis(mask.columns, axis=1)
adv = v.rolling(30, min_periods=10).mean().shift(1)
ret = np.log(P / P.shift(1))
sd = ret.rolling(30, min_periods=10).std()
MOM = {"m7": rk(p7.where(sh(mask) == True)), "m28": rk((P / P.shift(28) - 1).where(sh(mask) == True)), "fund": rk(fd.rolling(7).sum().shift(1).where(sh(mask) == True)),
       "vol": rk(sd.where(sh(mask) == True)), "adv": rk(adv.where(sh(mask) == True))}
end = "2026-11-01"


def resid(x):
    """what is left of a rank after momentum, funding, volatility and volume, fitted each day across coins"""
    out = x.copy() * np.nan
    M = np.stack([m.to_numpy() for m in MOM.values()], 2)
    Y = x.to_numpy()
    for i in range(len(x)):
        k = np.isfinite(Y[i]) & np.isfinite(M[i]).all(1)
        if k.sum() >= 30:
            Z = np.c_[np.ones(k.sum()), M[i][k]]
            out.iloc[i, np.flatnonzero(k)] = Y[i][k] - Z @ np.linalg.lstsq(Z, Y[i][k], rcond=None)[0]
    return out


def port(x, h, cut=.2, inv=False, cost=.0015, legs=False, late=0):
    r = x.rank(axis=1, pct=True)
    n = x.notna().sum(axis=1)
    z = 1 / sd.clip(lower=.02) if inv else 1.0
    a, b = ((r > 1 - cut) * 1.0 * z).fillna(0), ((r <= cut) * 1.0 * z).fillna(0)
    L = (a.div(a.sum(axis=1).replace(0, np.nan), axis=0).where(n >= 15) / 2).fillna(0).rolling(h, min_periods=1).mean().shift(late).fillna(0)
    S = (b.div(b.sum(axis=1).replace(0, np.nan), axis=0).where(n >= 15) / 2).fillna(0).rolling(h, min_periods=1).mean().shift(late).fillna(0)
    w = L - S
    if legs:
        m = R.where(sh(mask) == True).mean(axis=1)
        return (L * R).sum(axis=1) - L.sum(axis=1) * m, -(S * R).sum(axis=1) + S.sum(axis=1) * m
    return (w * R).sum(axis=1) - w.diff().abs().sum(axis=1) * cost


cut = lambda s: s[(s.index >= "2022-12-01") & (s.index < end)]
G = {"lean": Fx["lean"], "size": Fx["size"], "both": rk(Fx["lean"] + Fx["size"])}
G |= {k + "_res": resid(G[k]) for k in ("lean", "size", "both")}
G["retail_res"] = resid(rk(-sh(A["ls_last"].where(mask))))
G["mom7"], G["mom28"], G["lowfund"] = MOM["m7"], MOM["m28"], -MOM["fund"]
V, V2 = {}, {}
for k, h, c, inv in itertools.product(G, (2, 3, 5, 7), (.1, .2, .3), (False, True)):
    n = f"{k}|{h}|{c}|{'inv' if inv else 'flat'}"
    V[n], V2[n] = cut(port(G[k], h, c, inv)), cut(port(G[k], h, c, inv, .003))
V, V2 = pd.DataFrame(V), pd.DataFrame(V2)
V.astype("float32").to_parquet(D / "whale_versions.parquet")
T = pd.DataFrame({k: st(V[k]) for k in V}).T
log("binance_whales2", [dict(name=k, **T.loc[k]) for k in T.index])
T["f"] = [k.split("|")[0] for k in T.index]
print("by fact: median Sharpe", T.groupby("f").sh.median().round(2).to_dict())
own = [k for k in V if not k.startswith(("mom", "lowfund"))]
for nm2, cols in (("all whale facts", own), ("residual only", [k for k in own if "_res" in k]), ("size only", [k for k in own if k.startswith("size")])):
    r, r2 = [], []
    for a in pd.date_range("2024-01-01", "2026-07-01", freq="6MS"):
        h = V[cols][V.index < a]
        b = (h.mean() / h.std()).nlargest(5).index
        w = (V.index >= a) & (V.index < a + pd.DateOffset(months=6))
        r.append(V.loc[w, b].mean(axis=1))
        r2.append(V2.loc[w, b].mean(axis=1))
    r, r2 = pd.concat(r), pd.concat(r2)
    print("rolling", nm2, len(cols), st(r), yr(r), "| 2x cost", st(r2))
    r.rename("ret").rename_axis("date").to_csv(D / f"whale_roll_{nm2.replace(' ', '_')}.csv")
for k in ("both", "size_res", "lean_res"):
    x = cut(port(G[k], 3))
    a, b = (cut(z) for z in port(G[k], 3, legs=True))
    print(k, "3 days", st(x), yr(x), "| a day late", st(cut(port(G[k], 3, late=1)))["sh"], "| long leg over the market", st(a)["cagr"], "short leg", st(b)["cagr"], "| t", round(x.mean() / x.std() * len(x) ** .5, 1))
    x.rename("ret").rename_axis("date").to_csv(D / f"whale_{k}.csv")
rng = np.random.default_rng(0)
nul = []
for _ in range(40):
    p = rng.permutation(len(mask.columns))  # one wrong coin name for each coin, all days
    x = pd.DataFrame(G["both"].to_numpy()[:, p], G["both"].index, G["both"].columns).where(G["both"].notna())
    nul.append(st(cut(port(x, 3)))["sh"])
print("names shuffled: Sharpe mean %.2f best %.2f" % (np.mean(nul), max(nul)))
