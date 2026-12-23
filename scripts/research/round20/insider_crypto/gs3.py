"""GMX, step 4: how fast does the signal decay? 4-hour steps, crowd and top accounts by t-stat, big coins and the rest."""
import numpy as np
import pandas as pd

from gs import A, DA, DQ, F, NA, NC, NT, P, S, coins, f, idx, md, mon, z as Z
from stats import log, st, yr


def held4(weights):
    N, G = np.zeros((NT, NC), "float32"), np.zeros((NT, NC), "float32")
    for m in range(4, len(mon)):
        w = weights[m]
        k = w[A] > 0
        s = slice(md[m] * 6, md[m + 1] * 6 if m + 1 < len(mon) else NT)
        N[s] = np.bincount(F[k], DQ[k], NT * NC).reshape(NT, NC).cumsum(0)[s] * P[s]
        G[s] = np.bincount(F[k], DA[k], NT * NC).reshape(NT, NC).cumsum(0)[s] * P[s]
    return np.nan_to_num(N), np.nan_to_num(G)


def pick(n):
    W = []
    for g in S:
        w = np.zeros(NA)
        if len(g):
            w[g.index[(g["t"].rank(ascending=False) <= n) & (g["t"] > 0)]] = 1
        W.append(w)
    return W


GR = {"crowd": held4([np.ones(NA)] * len(mon)), "top100": held4(pick(100)), "top200": held4(pick(200))}
R = np.vstack([np.nan_to_num(P[1:] / P[:-1] - 1), np.zeros(NC)]) - f[coins].reindex(idx).fillna(0).to_numpy()
a0 = md[4] * 6
for nm, cs in (("BTC ETH SOL", ["BTC", "ETH", "SOL"]), ("others", [c for c in coins if c not in ("BTC", "ETH", "SOL")])):
    ci = [coins.index(c) for c in cs]
    for g, (N, G) in GR.items():
        s = pd.DataFrame(np.where(G > 1e6, N / np.maximum(G, 1), np.nan)[:, ci]).iloc[a0:]
        r = pd.DataFrame(R[a0:, :][:, ci], s.index)
        for tag, x in (("level", s), ("change 1 bar", s.diff()), ("change 1 day", s.diff(6)), ("change 3 days", s.diff(18))):
            line = []
            for lag in (0, 1, 2, 3, 6, 12, 30):
                y = r.shift(-lag)
                c = [x[k].corr(y[k]) for k in x if x[k].notna().sum() > 1000]
                n = x.notna().sum().sum()
                line.append(f"{np.nanmean(c):+.4f}")
            print(f"{nm:12s} {g:7s} {tag:14s} corr with the 4-hour return 0,1,2,3,6,12,30 bars later:", " ".join(line), "n", int(n))
MAJ = [coins.index(c) for c in ("BTC", "ETH", "SOL")]
V, V0 = {}, {}
for g, (N, G) in GR.items():
    s = pd.DataFrame(np.where(G > 1e6, N / np.maximum(G, 1), np.nan)[:, MAJ])
    for n in (1, 6, 18):
        for hl in (0, 3, 6):
            x = s.diff(n)
            y = (x / x.rolling(540, min_periods=120).std()).clip(-2, 2).fillna(0) / 2
            y = y.ewm(halflife=hl).mean() if hl else y
            w = (y / 3).to_numpy()
            for sg in (1, -1):
                g0 = (sg * w * R[:, MAJ]).sum(1)
                c = np.abs(np.diff(w, axis=0, prepend=0)).sum(1) * .0007
                for k, p in ((V, g0 - c), (V0, g0)):
                    q = pd.Series(p, idx).iloc[a0:]
                    k[f"{g}|chg{n}|hl{hl}|{'follow' if sg > 0 else 'fade'}"] = (1 + q[q.index < "2026-11-30"]).resample("D").prod() - 1
V, V0 = pd.DataFrame(V), pd.DataFrame(V0)
T = pd.DataFrame({k: st(V[k]) for k in V}).T
T["gross_sh"] = [st(V0[k])["sh"] for k in V]
log("gmx_4h", [dict(name=k, **T.loc[k]) for k in T.index])
for k in T.gross_sh.sort_values(ascending=False).index[:6]:
    print(k, T.loc[k].to_dict(), yr(V[k]))
