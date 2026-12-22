"""Bet against (or with) Hyperliquid vaults: their real positions each midnight UTC, scaled by their money, traded on Binance perps at the 00:00 open one hour after the last trade counted."""
import json, glob, sys, numpy as np, pandas as pd
from vaults import *
sys.path.insert(0, "../flowbook"); from lib import Panel
P = Panel(); DAYS = P.idx[P.idx >= "2024-01-01"]; COL = {k.split(":")[1][:-4]: k for k in P.cols}
def key(c): c = c.split(":")[0] if ":" in c else c; return COL.get("1000" + c[1:]) if c[0] == "k" and c[1:].isupper() else COL.get(c) or COL.get("1000" + c)
def positions(files=None):
    """name -> days x coins frame of signed dollars held at each day's start, using trades up to 23:00 the day before."""
    out = {}
    for f in files or glob.glob("data/fills/*.json"):
        d = json.load(open(f)); a = f.split("/")[-1][:-5]
        if d["hft"] or not d["rows"]: continue
        r = pd.DataFrame(d["rows"], columns=["h", "c", "pos", "fee", "vol", "px", "s0"]); r = r[~r.c.str.contains(":")]; r["k"] = [key(c) for c in r.c]; r = r.dropna(subset=["k"])
        if not len(r): continue
        r["t"] = pd.to_datetime((r.h + 1) * 3600, unit="s", utc=True); q = r.pivot_table(index="t", columns="k", values="pos", aggfunc="last").sort_index().ffill()
        w = q.reindex(q.index.union(DAYS)).ffill().reindex(DAYS); m = np.array([1 / 1000 if ":1000" in k and "1000000" not in k else 1. for k in w.columns])   # coins per Binance contract
        kk = np.array([1000. if any(c[0] == "k" and c[1:].isupper() for c in r.c[r.k == k].unique()) else 1. for k in w.columns]); w = w * m * kk; w = w[w.index <= pd.Timestamp(max(d["rows"][-1][0] * 3600, 0), unit="s", tz="UTC") + pd.Timedelta(days=30)].reindex(DAYS)
        out[a] = (w * P.o.reindex(DAYS)[w.columns]).fillna(0)
    return out
def flags(V):
    """vault -> what was known each day (weekly refresh): money, 30-day return, deepest fall, current fall."""
    from vault_pick import feats
    F = {}; I = {v["a"]: i for i, v in enumerate(V)}
    for g in range(15, len(G)):
        f = feats(V, G[g], 1e4); f["d"] = GRID[g].tz_localize("UTC"); F[g] = f.reset_index()
    A = pd.concat(F.values()); A["a"] = [V[i]["a"] for i in A.i]; return A
def cost(T): return (T - (T.shift(1) * (1 + P.ret.reindex(DAYS)[T.columns].fillna(0))).fillna(0)).abs().mul(pd.Series(P.side, P.cols)[T.columns], axis=1).sum(axis=1)
def pnl(T): return (T * P.net.reindex(DAYS)[T.columns].fillna(0)).sum(axis=1)
def st(r):
    r = r[r.ne(0).cumsum() > 0]; eq = (1 + r).cumprod(); return f"ann {r.mean() * 365:7.1%} sh {r.mean() / r.std() * 365 ** .5:5.2f} dd {(1 - eq / eq.cummax()).max():4.0%} | " + " ".join(f"{y}:{x.mean() * 36500:.0f}" for y, x in r.groupby(r.index.year))
if __name__ == "__main__":
    V = load(); grid(V); X = positions(); A = flags(V); A = A[A.a.isin(X)]; print(len(X), "vaults with followable trades,", A.a.nunique(), "ever big enough")
    A["day"] = A.d; sets = {"all": A.usd > 0, "dd>30%": A.dd > .3, "dd>50%": A.dd > .5, "r30<-15%": A.r30 < -.15, "dd<10%": A.dd < .1, "r30>15%": A.r30 > .15, "sr top": A.sr > 1.5}
    for k, s in sets.items():
        B = pd.DataFrame(0., DAYS, P.cols); N = pd.Series(0., DAYS)
        for a, g in A[s].groupby("a"):
            on = pd.Series(1., g.day).reindex(DAYS.union(g.day.values)).ffill(limit=6).reindex(DAYS).fillna(0); w = X[a]; e = pd.Series(g.usd.to_numpy(), g.day).reindex(DAYS, method="ffill"); w = w.div(e, axis=0).mul(on, axis=0).replace([np.inf, -np.inf], 0).fillna(0)
            gr = w.abs().sum(axis=1); w = w.div(gr.clip(lower=1), axis=0); B[w.columns] += w; N += (gr > 0) * on
        T = B.div(N.clip(lower=5), axis=0); r, c = pnl(T), cost(T); print(f"{k:9s} avg vaults {N.mean():4.1f} net {T.sum(axis=1).mean():5.2f} gross {T.abs().sum(axis=1).mean():4.2f} | follow, no costs {st(r)}"); print(" " * 20, "FADE after costs", st(-r - c))
