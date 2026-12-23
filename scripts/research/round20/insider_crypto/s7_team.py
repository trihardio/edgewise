"""Team & Fund Exit: only posts that name a team, foundation, treasury, fund or market maker selling a coin or sending it to an exchange. Short, hedged.

First seen on Lookonchain, OnchainLens, ai_9684xtpa (August 2024 on), written down, then confirmed once on BlockBeats before August 2024. Here: all posts together, a rolling choice, controls.
"""
import itertools
import re

import numpy as np
import pandas as pd

from ev import D, H, panel
from evbook import MAJ, Sim
from parse import events
from stats import ex_best, log, st, yr
from zh import events_zh

E = pd.concat([events_zh("theblockbeats"), events("lookonchainchannel"), events("OnchainLens"), events_zh("ai_9684xtpa")]).sort_values("t").reset_index(drop=True)
o, f, v = panel()
a = pd.Timestamp("2022-10-01")
o, f, v = (x[x.index >= a] for x in (o, f, v))
S = Sim(o, f, v, 2e6)
E = E[E.coin.isin(o.columns) & ~E.coin.isin(MAJ) & (E.t >= "2022-12-01") & (E.t < o.index[-2])].reset_index(drop=True)
X = E[(E.side < 0) & ~E.perp]
Y = E[(E.side > 0) & ~E.perp]
T0 = X[X.team]
print("team/fund sell posts", len(T0), "coins", T0.coin.nunique(), "days", T0.t.dt.date.nunique(), "by year", T0.groupby(T0.t.dt.year).size().to_dict())
tt = lambda x: round(float((lambda w: w.mean() / w.std() * len(w) ** .5)((1 + x).resample("W").prod() - 1)), 1)


def line(k, x, h=42):
    if len(x) < 12:
        return None
    t, u = S.run(x, h, detail=True)[1], S.run(x, h, detail=True, hedge="twins")[1]
    print(f"  {k:26s} n={len(t):3d} avg {t.r.mean() * 100:+.2f}% med {t.r.median() * 100:+.2f}% t {t.r.mean() / t.r.std() * len(t) ** .5:+.1f} win {(t.r > 0).mean():.2f} | twins {u.r.mean() * 100:+.2f}% t {u.r.mean() / u.r.std() * len(u) ** .5:+.1f}")
    return t


print("7 days, hedged BTC+ETH, after costs:")
tr = line("all team/fund", T0)
for y in (2023, 2024, 2025, 2026):
    line(str(y), T0[T0.t.dt.year == y])
line("December 2026", T0[T0.t >= "2026-12-01"])
F = re.compile(r"foundation|team|project|treasury|deployer|develop|devs?\b|founder|vesting|unlock|insider|团队|基金会|项目方|部署|开发|创始|解锁|归属|国库", re.I)
full = {(c, i): x for c in ("theblockbeats", "lookonchainchannel", "OnchainLens", "ai_9684xtpa") for i, x in pd.read_json(D / f"tg_{c}.jsonl", lines=True)[["id", "x"]].itertuples(index=False)}
own = pd.Series([bool(F.search(full.get((c, i), ""))) for c, i in zip(T0.ch, T0.id)], T0.index)
line("team, foundation, project", T0[own])
line("fund or market maker", T0[~own])
for c in T0.ch.unique():
    line(c, T0[T0.ch == c])
for h in (6, 18, 84, 180):
    line(f"held {h // 6} days", T0, h)
d = S.run(T0, 42)
d = d[d.index >= "2022-12-01"]
print("book, 10% a trade:", st(d), yr(d), "weekly t", tt(d), "| 2x cost", st(S.run(T0, 42, cost=2)[d.index]), "| a day late", st(S.run(T0, 42, delay=6)[d.index]), "| 20% a trade", st(S.run(T0, 42, w=.2)[d.index]), "| no best year", ex_best(d))
print("trades without the 10 best: %.2f%%" % (tr.r.sort_values().iloc[:-10].mean() * 100), "coins", tr.coin.nunique(), "| worst trades", (tr.r.nsmallest(4) * 100).round(0).tolist(), "| gross on average", round(np.abs(S.run(T0, 42, weights=True, hedge=None)).sum(1).mean(), 2))
rng = np.random.default_rng(0)
n1, n2, n3 = [], [], []
rest = X[~X.team]
for _ in range(200):
    e1 = T0.assign(t=T0.t + pd.to_timedelta(rng.uniform(-45, 45, len(T0)), unit="D"))
    n1.append(S.run(e1[(e1.t > o.index[0]) & (e1.t < o.index[-1])], 42, detail=True)[1].r.mean())
    cc = []
    for t, c in zip(T0.t, T0.coin):
        k = S.twins(min(o.index.searchsorted(t), len(o) - 1), o.columns.get_loc(c))
        cc.append(o.columns[rng.choice(k)] if len(k) else c)
    n2.append(S.run(T0.assign(coin=cc), 42, detail=True)[1].r.mean())
    n3.append(S.run(rest.sample(len(T0), random_state=int(rng.integers(1e9))), 42, detail=True)[1].r.mean())
for nm, n in (("same coin, moved dates", n1), ("look-alike coin", n2), ("same number of other sell posts", n3)):
    print(f"  luck, {nm}: {np.mean(n) * 100:+.2f}%, as good {np.mean(np.array(n) >= tr.r.mean()):.3f}")
# rolling choice: who, size of the sale, holding, hedge, and even the side
V, V2 = {}, {}
who = {"team": lambda e: e[e.team], "rest": lambda e: e[~e.team], "all": lambda e: e}
for (w, g), usd, h, hd, s in itertools.product(who.items(), (0, 1e6), (18, 42, 84), ("btceth", "alts", "twins"), (-1, 1)):
    e = g(X[X.usd >= usd]).assign(side=s)
    k = f"{w}|{usd / 1e6:.0f}M|{h}|{hd}|{'short' if s < 0 else 'long'}"
    V[k], V2[k] = S.run(e, h, hedge=hd), S.run(e, h, hedge=hd, cost=2)
V, V2 = (pd.DataFrame(x)[lambda x: x.index >= "2022-12-01"] for x in (V, V2))
Q = pd.DataFrame({k: st(V[k]) for k in V}).T
log("team_exit", [dict(name=k, **Q.loc[k]) for k in Q.index])
for k in (1, 5, 10):
    r, r2 = [], []
    for z in pd.date_range("2024-01-01", "2026-07-01", freq="6MS"):
        p = V[V.index < z]
        b = (p.mean() / p.std()).nlargest(k).index
        i = (V.index >= z) & (V.index < z + pd.DateOffset(months=6))
        r.append(V.loc[i, b].mean(axis=1))
        r2.append(V2.loc[i, b].mean(axis=1))
        if k == 5:
            print("  ", z.date(), list(b)[:3])
    r, r2 = pd.concat(r), pd.concat(r2)
    print(f"rolling best {k} of {V.shape[1]}", st(r), yr(r), "weekly t", tt(r), "| 2x", st(r2), "| no best year", ex_best(r))
    if k == 5:
        r.rename("ret").rename_axis("date").to_csv(H / "returns_team_fund_exit.csv")
d.rename("ret").rename_axis("date").to_csv(H / "returns_team_fund_exit_plain.csv")
tr.to_csv(D / "team_trades.csv", index=False)
