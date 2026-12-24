"""Opening Range Break v4: joined result, costs, delay, luck, and dependence on few days. Nine random orders a line; both periods."""
import numpy as np, pandas as pd
from orb import *
ST = dict(old="2020-05-29", new="2025-04-24"); A = {n: load(n) for n in ST}; S = {n: signals(A[n]) for n in ST}; L = pd.read_csv(H.parent / "rule_files/returns_opening_range_v4.csv", index_col=0, parse_dates=True).ret
def go(name, sg=None, ns=5, **k):
    out = []; P = []
    for n in ST:
        z = (sg or S)[n]; z = z if isinstance(z, list) else [z] * ns; log = []; M = pd.concat([run(A[n], z[i], seed=i, start=ST[n], log=log, **k) for i in range(ns)], axis=1); P.append(M)
        c = sorted(float(stats(M[x])["cagr"]) for x in M); R = np.array([q[5] for q in log]); out.append(f"{n} {np.median(c):5.1f} ({c[0]}..{c[-1]}) fall {np.median([stats(M[x])['dd'] for x in M]):.1f} R {R.mean():+.2f} n {len(R) // ns}")
    J = pd.concat(P); y = len(J) / 242; e = [100 * ((1 + J[x]).prod() ** (1 / y) - 1) for x in J]; a = J.mean(axis=1); print(f"{name:36s}", " | ".join(out), f"| joined median {np.median(e):.1f} sharpe {np.median([J[x].mean() / J[x].std() * 242 ** .5 for x in J]):.2f}", flush=True); return J
J = go("as written", ns=9); a = J.mean(axis=1); a.rename("ret").rename_axis("date").to_csv(H / "returns_orb_rebuilt.csv"); print("correlation with the lab's file, by period", round(a[:"2023"].corr(L[:"2023"]), 2), round(a["2025":].corr(L["2025":]), 2), "years", {k: float(v) for k, v in years(a).items()})
med = J.iloc[:, int(np.argsort([(1 + J[x]).prod() for x in J])[4])]; w = lambda f: round(100 * float((med.groupby(pd.Grouper(freq=f)).apply(lambda g: (1 + g).prod() - 1 if len(g) else np.nan).dropna() > 1e-9).mean())); print("median account: green days", round(100 * float((med > 1e-9).mean())), "weeks", w("W"), "months", w("ME"), "worst", med.idxmin().date(), round(100 * med.min(), 1), "years", {k: float(v) for k, v in years(med).items()})
for n in ("2020-12", "2021-01"): print(n, "mine", round(100 * ((1 + a[n]).prod() - 1), 1), "lab", round(100 * ((1 + L[n]).prod() - 1), 1))
go("double costs", cost=2.); go("triple costs", cost=3.); go("an hour late", late=1); go("no volume limit", vol=1e9); go("without the bull gate", {n: signals(A[n], gate=False) for n in ST})
v = {n: S[n] & (pd.DataFrame(np.nan_to_num(A[n]["V"] * A[n]["C"] * A[n]["rawk"])).rolling(140, min_periods=70).mean().to_numpy() * 7 >= 1e9) for n in ST}; go("only stocks of Rp 1bn a day", v)
# luck: the same number of buys on each day, any 10:00 or 11:00 bar of a stock in the same state
def rnd(n, seed):
    r = np.random.default_rng(seed); p = signals(A[n], orb=False); T = pd.DatetimeIndex(A[n]["T"]).normalize(); o = np.zeros_like(p); cnt = pd.Series(S[n].sum(1)).groupby(T).sum()
    for d, c in cnt[cnt > 0].items():
        t = np.flatnonzero(T == d); i, j = np.nonzero(p[t]); q = r.choice(len(i), min(int(c), len(i)), False); o[t[i[q]], j[q]] = True
    return o
go("random hour, same state and days", {n: [rnd(n, q) for q in range(5)] for n in ST})
def shuf(n, seed):  # the state's own days, not the trigger's
    r = np.random.default_rng(seed); p = signals(A[n], orb=False); i, j = np.nonzero(p); q = r.choice(len(i), int(S[n].sum()), False); o = np.zeros_like(p); o[i[q], j[q]] = True; return o
go("random hour, same state, any day", {n: [shuf(n, q) for q in range(5)] for n in ST})
for n in ST:
    t = pd.read_csv(H / f"data/orb_trades_{n}.csv", parse_dates=["buy"]); d = t.groupby(t.buy.dt.normalize()).ret.mean(); print(n, "average entry day", round(100 * d.mean(), 2), "without the five best", round(100 * d.drop(d.nlargest(5).index).mean(), 2), "best names", t.nlargest(4, "ret")[["sym", "ret"]].round(2).values.tolist())
