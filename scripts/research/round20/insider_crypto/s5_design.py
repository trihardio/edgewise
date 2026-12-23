"""Design step on Lookonchain + OnchainLens + ai_9684xtpa only (August 2024 on). BlockBeats before August 2024 is not read here."""
import itertools

import numpy as np
import pandas as pd

from ev import D, panel
from evbook import MAJ, Sim
from parse import events
from stats import log, st, yr
from zh import events_zh

E = pd.concat([events("lookonchainchannel"), events("OnchainLens"), events_zh("ai_9684xtpa")]).sort_values("t").reset_index(drop=True)
o, f, v = panel()
lo = pd.Timestamp("2024-06-01")
o, f, v = (x[x.index >= lo] for x in (o, f, v))
S = Sim(o, f, v, 2e6)
E = E[E.coin.isin(o.columns) & ~E.coin.isin(MAJ) & (E.t < o.index[-1])].reset_index(drop=True)
i = np.minimum(o.index.searchsorted(E.t), len(o) - 1)
c = o.columns.get_indexer(E.coin)
E["rel"] = E.usd / S.vol[i, c]
E["p7"] = S.past[i, c]
E["sd"] = S.sd[i, c]
E.to_parquet(D / "design_events.parquet")
X = E[(E.side < 0)]
print("sell events", len(X), "spot", int((~X.perp).sum()), "days", X.t.dt.date.nunique(), "| dollars/daily volume quartiles", X.rel.quantile([.25, .5, .75]).round(3).tolist())
V = {}
for spot, rel, h, hd, rk, w in itertools.product((True, False), (0, .02, .1), (18, 42, 84), ("btceth", "alts", "twins"), (None, .05), (.1, .2)):
    e = X[(~X.perp | (not spot)) & (X.rel >= rel)]
    V[f"{'spot' if spot else 'all'}|rel{rel}|{h}|{hd}|{'risk' if rk else 'flat'}|{w}"] = S.run(e, h, w=w, hedge=hd, risk=rk)
V = pd.DataFrame(V)
V = V[V.index >= "2024-08-06"]
V.astype("float32").to_parquet(D / "design_versions.parquet")
T = pd.DataFrame({k: st(V[k]) for k in V}).T
log("design_supply", [dict(name=k, **T.loc[k]) for k in T.index])
P = pd.DataFrame([k.split("|") for k in T.index], T.index, ["spot", "rel", "h", "hedge", "size", "w"])
for a in P:
    print(a, T.groupby(P[a])[["sh", "cagr", "dd"]].mean().round(2).T.to_dict())
for k in T.sh.sort_values(ascending=False).index[:6]:
    print(k, T.loc[k].to_dict(), yr(V[k]))
e = X[~X.perp]
q = {"all": e, "team": e[e.team], "not team": e[~e.team], "smart": e[e.smart], "rel<2%": e[(e.rel < .02)], "rel 2-10%": e[(e.rel >= .02) & (e.rel < .1)], "rel>10%": e[e.rel >= .1],
     "up>20% in 7d": e[e.p7 > .2], "-10..20%": e[(e.p7 <= .2) & (e.p7 > -.1)], "down>10%": e[e.p7 <= -.1], "wild coin": e[e.sd > .08], "calm coin": e[e.sd <= .08],
     "2024": e[e.t.dt.year == 2024], "2025": e[e.t.dt.year == 2025], "2026": e[e.t.dt.year == 2026]}
for k, x in q.items():
    d, t = S.run(x, 42, detail=True, hedge="btceth")
    u = S.run(x, 42, detail=True, hedge="twins")[1]
    print(f"{k:14s} n={len(t):3d} avg {t.r.mean() * 100:+.2f}% med {t.r.median() * 100:+.2f}% t {t.r.mean() / t.r.std() * len(t) ** .5:+.1f} win {(t.r > 0).mean():.2f} | against twins {u.r.mean() * 100:+.2f}% t {u.r.mean() / u.r.std() * len(u) ** .5:+.1f}")
