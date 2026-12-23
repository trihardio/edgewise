"""Second reviewer's own plain-Python versions of the voters and the account, written from the rule text, against core.c. python pycheck.py"""
import sys
import numpy as np, pandas as pd
from core import *

D = load(); S = Sim(D); d = D["days"]; T, N = D["C"].shape; F = S.a["F"]; at = lambda x: d.searchsorted(pd.Timestamp(x))
O, L, C_, tk, adj, v20 = (D[k].astype("float64") for k in ("O", "L", "C", "tk", "adj", "v20")); lead, smp = D["lead"], D["smp"]
flagx = lambda t, j, tr: C_[t, j] < D["hi22"][t, j] - tr * D["a22"][t, j] or C_[t, j] < D["ma100"][t, j]


def leaders(v, a, b, cap=1e8):
    q, g, K, filt, stop, trail = v; pos, cash, eq, r = {}, cap, cap, []
    for t in range(a, b):
        z = cap / eq; cash *= z; [p.__setitem__(0, p[0] * z) for p in pos.values()]; eq = cap                    # always a Rp 100m account
        for j in [j for j, p in pos.items() if p[2] and not D["nosell"][t, j]]: cash += pos.pop(j)[0] * (O[t, j] - tk[t, j]) * .9975
        if D["gate"][g, t - 1]:
            c = [j for j in np.argsort(-np.where(lead[t - 1] & np.isfinite(smp[t - 1]), smp[t - 1], -9), kind="stable")[:60] if lead[t - 1, j] and smp[t - 1, j] >= q]
            mu = np.clip(.75 + 2 * (D["br"][t - 1] - .4), .75, 1.25)
            for j in c:
                if len(pos) >= K: break
                if j in pos or D["nobuy"][t, j] or (filt and not D["r5"][t - 1, j] < .2): continue
                px = O[t, j] + tk[t, j]; lot = 100 * px / adj[t, j]; n = int(min(eq / K * mu, .05 * v20[t - 1, j], cash / 1.0015) / lot + 1e-9)
                if n: cash -= n * lot * 1.0015; pos[j] = [n * lot / px, O[t, j] - stop * D["a14"][t - 1, j], False, 0]
        for j in list(pos):
            if D["tr"][t, j] and L[t, j] <= pos[j][1] and not D["nosell"][t, j]: cash += pos[j][0] * (min(O[t, j], pos[j][1]) - tk[t, j]) * .9975; del pos[j]
        for j in list(pos):
            p = pos[j]
            if D["tr"][t, j]: p[3] = 0; p[2] = p[2] or flagx(t, j, trail)
            else:
                p[3] += 1
                if p[3] >= 60: cash += .5 * p[0] * F[t, j]; del pos[j]
        e = cash + sum(p[0] * F[t, j] for j, p in pos.items()); r.append(e / eq - 1); eq = e
    return np.array(r)


def account(W, a, b, rate, cap=1e8):
    sh, cash, eq, r, idle = np.zeros(N), cap, cap, [], np.zeros(N, int)
    for t in range(a, b):
        z = cap / eq; cash *= z; sh *= z; eq = cap; o = np.where(D["tr"][t], O[t], F[t - 1]); val = np.where(sh > 0, sh * np.nan_to_num(o), 0); e = cash + val.sum(); w = np.minimum(W[t - 1], .1) * e
        for j in np.flatnonzero((sh > 0) & ~D["nosell"][t]):
            lot = 100 * O[t, j] / adj[t, j]
            q = sh[j] if W[t - 1, j] <= 0 else min(sh[j], np.floor((val[j] - w[j]) / lot + 1e-9) * lot / O[t, j]) if val[j] - w[j] > .01 * e else 0
            cash += q * (O[t, j] - tk[t, j]) * .9975; sh[j] -= q; val[j] -= q * O[t, j]
        gap = w - val
        for j in np.argsort(-gap, kind="stable"):
            if gap[j] <= .01 * e: break
            if D["nobuy"][t, j]: continue
            px = O[t, j] + tk[t, j]; lot = 100 * px / adj[t, j]; n = np.floor(min(gap[j], .05 * v20[t - 1, j], cash / 1.0015) / lot + 1e-9)
            if n >= 1: cash -= n * lot * 1.0015; sh[j] += n * lot / px
        idle = np.where((sh > 1e-9) & ~D["tr"][t], idle + 1, 0); x = np.where(sh > 1e-9, sh * np.nan_to_num(F[t]), 0); dead = idle >= 60; cash += .5 * x[dead].sum(); sh[dead] = 0; x[dead] = 0
        cash *= 1 + rate[t]; e = cash + x.sum(); r.append(e / eq - 1); eq = e
    return np.array(r)


a, b = at("2019-06-01"), T; cand = order(smp, lead, 60)
for v in ((.9, 2, 7, 0, 3., 3.), (.85, 0, 15, 1, 5., 4.), (.95, 5, 5, 0, 5., 2.5)):
    x = leaders(v, a, b); y = S.leaders(v, a, cand)[a:]; print("voter", v, "mine", round(100 * ((1 + x).prod() - 1), 1), "core.c", round(100 * ((1 + y).prod() - 1), 1), "largest daily gap", abs(x - y).max().round(6), flush=True)
z = np.load(ME / "data/weights_1.npz"); W = .5 * z["WL"].astype("float64") + .5 * z["WN"]; W = np.where(W < .015, 0, W); W *= np.minimum(1.25, 1 / np.maximum(W.sum(1), 1e-9))[:, None]
b0 = at("2011-01-01"); R_ = rates(d); x = account(W, b0, T, R_); y = S.account(b0, W, R_)["ret"][b0:]; print("account", stat(x, d[b0:]), stat(y, d[b0:]), "largest daily gap", abs(x - y).max().round(6))
