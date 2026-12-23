"""GMX, step 3: follow the crowd, and the top-100-by-t-stat group with other sizes of group. Rolling choice, 2x cost, one day late."""
import numpy as np
import pandas as pd

import gs  # reruns step 2 quietly enough; gives grp, signal, book, scores
from gs import NA, S, V, book, days, grp, held, mon, signal
from stats import log, st, yr

U = {}
for how in ("raw", "sign", "z"):
    for uni in ("maj", "all"):
        s = signal(*grp["crowd"], how)
        U[f"crowdfollow|{how}|{uni}"] = book(s, uni)
        ch = np.diff(s, axis=0, prepend=0)
        for n in (3, 10):
            y = pd.DataFrame(ch).rolling(n).sum().fillna(0).to_numpy().clip(-1, 1)
            U[f"crowdchange{n}|{how}|{uni}"] = book(y, uni)
            U[f"crowdchangefade{n}|{how}|{uni}"] = book(-y, uni)
H = {}
for n in (25, 50, 200, 400):
    W = []
    for g in S:
        w = np.zeros(NA)
        if len(g):
            w[g.index[(g["t"].rank(ascending=False) <= n) & (g["t"] > 0)]] = 1
        W.append(w)
    H[n] = held(W)
    for how in ("raw", "sign", "z"):
        for uni in ("maj", "all"):
            U[f"t_top{n}|{how}|{uni}"] = book(signal(*H[n], how), uni)
U = pd.DataFrame(U)
U = U[(U.index >= mon[4]) & (U.index < "2026-11-30")]
T = pd.DataFrame({k: st(U[k]) for k in U}).T
log("gmx_follow2", [dict(name=k, **T.loc[k]) for k in T.index])
T["fam"] = [k.split("|")[0] for k in T.index]
print("STEP3 by family (mean, max Sharpe)", T.groupby("fam").sh.agg(["mean", "max"]).round(2).T.to_dict("list"), sorted(T.fam.unique()))
for k in T.sh.sort_values(ascending=False).index[:4]:
    print(k, T.loc[k].to_dict(), yr(U[k]))
A = pd.concat([V, U], axis=1)
r = []
for a in pd.date_range("2024-07-01", "2026-07-01", freq="6MS"):
    h = A[A.index < a]
    r.append(A.loc[(A.index >= a) & (A.index < a + pd.DateOffset(months=6)), (h.mean() / h.std()).nlargest(5).index].mean(axis=1))
r = pd.concat(r)
print("rolling best 5 of all", A.shape[1], st(r), yr(r))
x = signal(*grp["t_top100"], "z")
print("t_top100 z all: 2x cost", st(book(x, "all", 2)[U.index]), "| a day late", st(book(np.roll(x, 1, 0), "all")[U.index]), "| crowd raw maj a day late", st(book(np.roll(signal(*grp["crowd"], "raw"), 1, 0), "maj")[U.index]))
rng = np.random.default_rng(1)
n = []
for _ in range(30):  # luck: 100 random eligible accounts each month
    W = []
    for g in S:
        w = np.zeros(NA)
        if len(g):
            w[rng.choice(g.index, min(100, len(g)), replace=False)] = 1
        W.append(w)
    n.append(st(book(signal(*held(W), "z"), "all")[U.index])["sh"])
print("100 random accounts, same rule: Sharpe mean %.2f sd %.2f best %.2f" % (np.mean(n), np.std(n), max(n)))
