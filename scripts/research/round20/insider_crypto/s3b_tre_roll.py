"""Treasury book, proof step: rolling choice each half year from earlier days only, look-alike control, wild jumps, December."""
import itertools

import numpy as np
import pandas as pd

from ev import D, panel
from evbook import Sim
from stats import log, st, yr

R = pd.read_parquet(D / "treasury_own.parquet")
R["day"] = pd.to_datetime(R.t, unit="s").dt.normalize()
q = R.groupby(["day", "coin"]).qty.last().unstack().resample("D").last().ffill(limit=5)
o, f, v = panel()
a = pd.Timestamp("2023-01-01")
S = Sim(o[o.index >= a], f[f.index >= a], v[v.index >= a], 1e6)


def evs(n, cut, kind):
    c = q / q.shift(n) - 1
    out = []
    for side, s in ((-1, (c < -cut) & (c > -.9)), (1, (c > cut) & (c < 9))):
        if kind in ("both", {-1: "shrank", 1: "grew"}[side]):
            e = (s & ~s.shift(1, fill_value=False)).stack()
            e = e[e].reset_index()[["day", "coin"]]
            out.append(pd.DataFrame(dict(t=e.day + pd.Timedelta("1D23h"), coin=e.coin, side=side)))
    return pd.concat(out).sort_values("t")


V, V2 = {}, {}
for n, cut, h, hd, kind in itertools.product((1, 3, 7), (.01, .02, .05), (18, 42, 84, 180), ("btceth", "alts"), ("shrank", "grew", "both")):
    k = f"{kind}|{n}|{cut}|{h}|{hd}"
    V[k], V2[k] = (S.run(evs(n, cut, kind), h, hedge=hd, risk=.05, cost=c) for c in (1, 2))
V, V2 = (pd.DataFrame(x)[lambda x: x.index >= "2023-03-15"] for x in (V, V2))
T = pd.DataFrame({c: st(V[c]) for c in V}).T
log("treasury_roll", [dict(name=c, **T.loc[c]) for c in T.index])
T["kind"] = [k.split("|")[0] for k in T.index]
print("versions", len(T), T.groupby("kind").sh.agg(["median", "max"]).round(2).T.to_dict())
for sub in ("shrank", "grew", "both", ""):
    A, A2 = (x[[c for c in x if c.startswith(sub)]] for x in (V, V2))
    for k in (5, 10):
        r, r2 = [], []
        for s in pd.date_range("2024-01-01", "2026-07-01", freq="6MS"):
            h = A[A.index < s]
            b = (h.mean() / h.std()).nlargest(k).index
            w = (A.index >= s) & (A.index < s + pd.DateOffset(months=6))
            r.append(A.loc[w, b].mean(axis=1))
            r2.append(A2.loc[w, b].mean(axis=1))
        r, r2 = pd.concat(r), pd.concat(r2)
        print(f"rolling best {k:2d} of {sub or 'all':7s}", st(r), yr(r), "| 2x cost", st(r2)["cagr"])
        if k == 5:
            r.to_frame("ret").to_parquet(D / f"tre_roll_{sub or 'all'}.parquet")
print("average of all:", {s: (st(V[[c for c in V if c.startswith(s)]].mean(axis=1)), yr(V[[c for c in V if c.startswith(s)]].mean(axis=1))) for s in ("shrank", "grew", "both")})
for kind in ("shrank", "grew"):
    e = evs(7, .02, kind)
    tr = S.run(e, 42, detail=True)[1]
    z = tr.groupby(tr.t.dt.year).r.agg(["size", "mean"]).round(3)
    print(kind, len(tr), "trades avg %.2f%% t %.1f win %.2f" % (tr.r.mean() * 100, tr.r.mean() / tr.r.std() * len(tr) ** .5, (tr.r > 0).mean()), z["size"].to_dict(), z["mean"].to_dict(), "without 5 best coins' trades avg %.2f%%" % (tr[~tr.coin.isin(tr.groupby("coin").r.sum().nlargest(5).index)].r.mean() * 100))
    rng = np.random.default_rng(0)
    n1, n2 = [], []
    for _ in range(100):
        t = [rng.choice(q.index[q[c].notna()][:-10]) for c in e.coin]
        n1.append(S.run(e.assign(t=pd.to_datetime(t) + pd.Timedelta("1D23h")), 42, detail=True)[1].r.mean())
        cc = []
        for t, c in zip(e.t, e.coin):
            i = min(o.index[o.index >= a].searchsorted(t), len(S.idx) - 1)
            k = S.twins(i, S.cols.get_loc(c)) if c in S.cols else []
            cc.append(S.cols[rng.choice(k)] if len(k) else c)
        n2.append(S.run(e.assign(coin=cc), 42, detail=True)[1].r.mean())
    print("   random dates %.2f%% (as good %.2f), look-alikes %.2f%% (as good %.2f)" % (np.mean(n1) * 100, np.mean(np.array(n1) >= tr.r.mean()), np.mean(n2) * 100, np.mean(np.array(n2) >= tr.r.mean())))
