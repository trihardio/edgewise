"""GMX smart money, step 2: follow the net position of proven accounts, fade the proven losers. Accounts ranked at each month start on earlier profit only.

120 versions + 6 crowd controls. Trades at a 00:00 UTC open on what the chain showed at least 5 minutes before. Rolling choice every half year.
"""
import json

import numpy as np
import pandas as pd

from ev import D, panel
from gmxlib import START
from stats import log, st, yr

d = pd.read_parquet(D / "gmx_moves.parquet")
X = pd.read_parquet(D / "gmx_daily.parquet")
coins = json.load(open(D / "gmx_coins.json"))
o, f, q = panel()
o, f = o[o.index >= START], f[f.index >= START]
P = o[coins].ffill().to_numpy(float)
idx, NT, NC, NA = o.index, len(o), len(coins), int(d.ai.max()) + 1
z = d.groupby(["ai", "c", "b"], sort=True).dq.sum().reset_index()
z["q"] = z.groupby(["ai", "c"]).dq.cumsum()
z["dabs"] = z.q.abs() - z.groupby(["ai", "c"]).q.shift(1).fillna(0).abs()
z = z[z.b < NT]
A, F, DQ, DA = z.ai.to_numpy(), (z.b * NC + z.c).to_numpy(), z.dq.to_numpy(), z.dabs.to_numpy()
mon = pd.date_range(START, idx[-1], freq="MS")
md = (mon - START).days.to_numpy()
day0 = np.arange(0, NT, 6)
ND = len(day0)
P0 = P[day0]


def scores():
    S = []
    for m in range(len(mon)):
        h = X[X.d < md[m]]
        g = h.groupby("a").agg(pnl=("pnl", "sum"), ex=("ex", "sum"), n=("d", "size"), sd=("pnl", "std"), mu=("pnl", "mean"))
        g = g[g.n >= 15]
        g["t"] = g.mu / g.sd * g.n ** .5
        g["roi"] = g.pnl / g.ex
        g["p90"] = h[h.d >= md[m] - 90].groupby("a").pnl.sum().reindex(g.index)
        S.append(g)
    return S


def held(weights):
    """net and gross dollars of a group per coin at each 00:00 open; weights[m] = 0/1 per account."""
    N, G = np.zeros((ND, NC)), np.zeros((ND, NC))
    for m in range(4, len(mon)):
        w = weights[m]
        k = w[A] > 0
        hi = md[m + 1] if m + 1 < len(mon) else ND
        s = slice(md[m], hi)
        n = np.bincount(F[k], DQ[k], NT * NC).reshape(NT, NC).cumsum(0)[day0][s]
        g = np.bincount(F[k], DA[k], NT * NC).reshape(NT, NC).cumsum(0)[day0][s]
        N[s], G[s] = n * P0[s], g * P0[s]
    return np.nan_to_num(N), np.nan_to_num(G)


S = scores()
grp = {"crowd": held([np.ones(NA)] * len(mon))}
for s in ("pnl", "t", "roi", "p90"):
    for nm in ("top10", "top100", "bot10", "bot100"):
        W = []
        for g in S:
            w = np.zeros(NA)
            if len(g):
                k = g[s].rank(pct=True) if nm.endswith("10") else g[s].rank(ascending=nm.startswith("bot"))
                pick = (k > .9 if nm == "top10" else k <= .1 if nm == "bot10" else k <= 100) & ((g[s] > 0) if nm.startswith("top") else (g[s] < 0))
                w[g.index[pick]] = 1
            W.append(w)
        grp[f"{s}_{nm}"] = held(W)
np.savez_compressed(D / "gmx_groups.npz", **{f"{k}|{i}": v[i].astype("float32") for k, v in grp.items() for i in (0, 1)})
R = np.nan_to_num(P0[1:] / P0[:-1] - 1)
R = np.vstack([R, np.zeros(NC)])
fu = f[coins].groupby(f.index.normalize()).sum().reindex(idx[day0]).fillna(0).to_numpy()
R = R - fu  # a long pays funding
days = idx[day0]
MAJ = [coins.index(c) for c in ("BTC", "ETH", "SOL")]


def signal(net, gross, how):
    s = np.where(gross > 1e6, net / np.maximum(gross, 1), 0)
    if how == "raw":
        return s
    if how == "sign":
        return np.sign(s) * (np.abs(s) > .2)
    x = pd.DataFrame(s)
    return ((x - x.rolling(60, min_periods=20).mean()) / x.rolling(60, min_periods=20).std().clip(lower=.05)).clip(-2, 2).fillna(0).to_numpy() / 2


def book(s, uni, cost=1.0):
    w = np.zeros_like(s)
    if uni == "maj":
        w[:, MAJ] = s[:, MAJ] / 3
    else:
        n = np.maximum((s != 0).sum(1, keepdims=True), 5)
        w = s / n
    c = np.where(np.isin(np.arange(NC), MAJ), .0007, .0015) * cost
    p = (w * R).sum(1) - (np.abs(np.diff(w, axis=0, prepend=0)) * c).sum(1)
    return pd.Series(p, days)


V = {}
for k, (n, g) in grp.items():
    side = -1 if ("bot" in k or k == "crowd") else 1
    for how in ("raw", "sign", "z"):
        for uni in ("maj", "all"):
            V[f"{k}|{how}|{uni}"] = book(side * signal(n, g, how), uni)
for s in ("pnl", "t", "roi", "p90"):
    for how in ("raw", "sign", "z"):
        for uni in ("maj", "all"):
            V[f"{s}_diff|{how}|{uni}"] = book((signal(*grp[f"{s}_top10"], how) - signal(*grp[f"{s}_bot10"], how)) / 2, uni)
V = pd.DataFrame(V)
V = V[(V.index >= mon[4]) & (V.index < "2026-11-30")]
V.astype("float32").to_parquet(D / "gmx_versions.parquet")
T = pd.DataFrame({k: st(V[k]) for k in V}).T
log("gmx_follow", [dict(name=k, **T.loc[k]) for k in T.index])
print("versions", len(T), "median Sharpe", T.sh.median(), "share above 0", (T.sh > 0).mean().round(2))
T["fam"] = [k.split("|")[0] for k in T.index]
print(T.groupby("fam").sh.agg(["mean", "max"]).round(2).sort_values("mean", ascending=False).T.to_string())
for k in T.sh.sort_values(ascending=False).index[:6]:
    print(k, T.loc[k].to_dict(), yr(V[k]))
r = []
for a in pd.date_range("2024-07-01", "2026-07-01", freq="6MS"):
    h = V[V.index < a]
    b = (h.mean() / h.std()).nlargest(5).index
    r.append(V.loc[(V.index >= a) & (V.index < a + pd.DateOffset(months=6)), b].mean(axis=1))
r = pd.concat(r)
print("rolling best 5:", st(r), yr(r))
print("BTC held:", st(pd.Series(R[:, MAJ[0]], days)[r.index]))
