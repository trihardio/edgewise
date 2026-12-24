"""The honest score: each January the facts and their signs are picked from a menu of 34 by what a simple best-fifth-minus-worst-fifth book of each earned before, then the pick book runs the year with them."""
import itertools
import sys

from f1_book import *

TAG = ("_clean" if "clean" in sys.argv else "") + ("_2x" if "2x" in sys.argv else "")
Z = np.load(H / ("data/facts_clean.npz" if "clean" in sys.argv else "data/facts.npz"))
U = TOP[200]
F = np.load(H / "data/fwd.npz")
net = np.where(U, F["ret7"] - F["fund7"], np.nan).astype(float)
net = np.clip(net, -1, 3)
yr = days.year.to_numpy()
RK, S = {}, {}
for k in Z.files:
    p = pct(np.where(np.isfinite(net) | U, Z[k], np.nan), U)
    RK[k] = np.nan_to_num(p - .5)
    n = np.isfinite(p).sum(1)
    s = (np.nanmean(np.where(p > .8, net, np.nan), 1) - np.nanmean(np.where(p <= .2, net, np.nan), 1)) / 2
    s[n < 20] = np.nan
    S[k] = s
t0 = days.get_loc(pd.Timestamp("2020-07-01"))
KW = dict(stop=.98, target=.95, size="range", cost=2. if "2x" in sys.argv else 1.)
R = {}
for rule in ("t1.5", "t2", "best5", "best8", "best12"):
    sc = np.full(U.shape, np.nan)
    said = {}
    for y in range(2021, 2027):
        e = days.get_loc(pd.Timestamp(f"{y}-01-01")) - 9
        T = {k: nw(v[t0:e], 7)[1] for k, v in S.items()}
        T = pd.Series(T).dropna()
        T = T[T.abs() > .3]
        o = T.reindex(T.abs().sort_values(ascending=False).index)
        o = o[o.abs() > float(rule[1:])] if rule[0] == "t" else o.head(int(rule[4:]))
        if len(o) < 3:
            o = T.reindex(T.abs().sort_values(ascending=False).index).head(3)
        said[y] = " ".join(("+" if v > 0 else "-") + k for k, v in o.items())
        d = yr == y
        sc[d] = np.where(U[d], sum(np.sign(v) * RK[k][d] for k, v in o.items()), np.nan)
    now = pct(sc, U)
    hold = pct(pd.DataFrame(np.where(U, now, np.nan)).rolling(14, min_periods=1).mean().to_numpy(), U)
    both = pct(np.where(U, now + hold, np.nan), U)
    for nm, x in (("today", now), ("today+14 days", both)):
        a = run(sc=x, **KW)[0]
        R[f"{rule} {nm}"] = a
        print(f"{rule:7s}{nm:14s}", st(a["2022":]), flush=True)
    if rule in ("t2", "best8"):
        for y in (2022, 2024, 2026):
            print("   ", y, said[y][:230])
R = pd.DataFrame(R)
print("the ten averaged", st(R["2022":].mean(axis=1)))
R.to_parquet(H / f"data/blind{TAG}.parquet")
R["2022":].mean(axis=1).rename("ret").rename_axis("date").to_csv(H / f"data/blind{TAG}.csv")
