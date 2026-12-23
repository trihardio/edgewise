"""Books on the wallet posts. Usage: s4_tg_book.py <name> channel ...  Writes data/tg_versions_<name>.parquet and prints luck checks for the plain rule."""
import itertools
import sys

import numpy as np
import pandas as pd

from ev import D, panel
from evbook import MAJ, Sim
from parse import events as en
from zh import events_zh
from stats import log, st, yr

name, chans = sys.argv[1], sys.argv[2:]
E = pd.concat([events_zh(c) if c in ("theblockbeats", "ai_9684xtpa") else en(c) for c in chans]).sort_values("t").reset_index(drop=True)
o, f, v = panel()
lo = E.t.min().normalize() - pd.Timedelta("40D")
o, f, v = (x[x.index >= lo] for x in (o, f, v))
S = Sim(o, f, v, 2e6)
E = E[E.coin.isin(o.columns) & ~E.coin.isin(MAJ) & (E.t < o.index[-1])]
kinds = {"sell>short": lambda e: e[e.side < 0], "buy>long": lambda e: e[e.side > 0], "buy>short": lambda e: e[e.side > 0].assign(side=-1),
         "both": lambda e: e, "any>short": lambda e: e.assign(side=-1)}
V = {}
for k, usd, spot, h, hd in itertools.product(kinds, (0, 1e6, 5e6), (False, True), (6, 18, 42, 84), (True, False)):
    e = kinds[k](E[(E.usd >= usd) & ~(E.perp & spot)])
    V[f"{k}|{usd / 1e6:.0f}M|{'spot' if spot else 'all'}|{h}|{'hedged' if hd else 'bare'}"] = S.run(e, h, hedge=hd)
V = pd.DataFrame(V)
V = V[V.index >= E.t.min().normalize()]
V.astype("float32").to_parquet(D / f"tg_versions_{name}.parquet")
T = pd.DataFrame({c: st(V[c]) for c in V}).T
log(f"tg_{name}", [dict(name=c, **T.loc[c]) for c in T.index])
T["k"], T["h"], T["hd"] = zip(*[(c.split("|")[0], int(c.split("|")[3]), c.split("|")[4]) for c in T.index])
print(name, len(E), "events", E.t.min().date(), E.t.max().date(), "versions", len(T))
print(T[T.hd == "hedged"].pivot_table(index="k", columns="h", values="sh", aggfunc="mean").round(2).to_string())
for c in T.sh.sort_values(ascending=False).index[:5]:
    print(c, T.loc[c, ["cagr", "sh", "dd"]].to_dict(), yr(V[c]))
# plain rule, fixed after the first look: spot sells and exchange deposits, any size, short 7 days, hedged
e = kinds["sell>short"](E[~E.perp])
d, tr = S.run(e, 42, detail=True)
b = d[d.index >= E.t.min().normalize()]
print("plain: ", st(b), yr(b), "| trades", len(tr), "coins", tr.coin.nunique(), "days", tr.t.dt.date.nunique(), "avg %.2f%% median %.2f%% win %.2f" % (tr.r.mean() * 100, tr.r.median() * 100, (tr.r > 0).mean()))
print("   without the 10 best trades avg %.2f%%, 2x cost" % (tr.r.nlargest(len(tr))[10:].mean() * 100), st(S.run(e, 42, cost=2)[b.index]), "one bar late", st(S.run(e, 42, delay=1)[b.index]), "a day late", st(S.run(e, 42, delay=6)[b.index]))
tr.to_parquet(D / f"tg_trades_{name}.parquet")
rng = np.random.default_rng(0)
past = (o / o.shift(42) - 1).to_numpy()
n1, n2 = [], []
for _ in range(100):
    e1 = e.assign(t=e.t + pd.to_timedelta(rng.uniform(-45, 45, len(e)), unit="D"))
    n1.append(S.run(e1[(e1.t > o.index[0]) & (e1.t < o.index[-1])], 42, detail=True)[1].r.mean())
    # same moment, another coin whose last 7 days looked most alike (one of the 10 nearest, traded over $2M a day)
    cc = []
    for t, c in zip(e.t, e.coin):
        i = min(o.index.searchsorted(t), len(o) - 1)
        p = np.where(S.alive[i] & (S.vol[i] >= 2e6), np.abs(past[i] - past[i, o.columns.get_loc(c)]), np.nan)
        p[o.columns.get_loc(c)] = np.nan
        cc.append(o.columns[rng.choice(np.argsort(np.where(np.isfinite(p), p, 9e9))[:10])])
    n2.append(S.run(e.assign(coin=cc), 42, detail=True)[1].r.mean())
for nm, n in (("same coin, date moved up to 45 days", n1), ("same date, look-alike coin", n2)):
    print(f"   luck, {nm}: avg {np.mean(n) * 100:+.2f}%, share as good {np.mean(np.array(n) >= tr.r.mean()):.2f}")
