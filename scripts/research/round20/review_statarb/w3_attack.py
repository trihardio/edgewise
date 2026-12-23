"""Weekend Snapback: attacks on my own rebuild. Fill quality, one-bet-a-weekend, no-choice average, dates, single names."""
import itertools, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
import w1_panel as w
from w1_panel import *
D, TR = pd.read_pickle(OUT / "wk.pkl"); X = pd.DataFrame(D)
h2 = X.index.month >= 7
a = X.mean(axis=1)[h2]; print("no choice, mean of 30:", np.round(st(a), 2), {m: round(100 * g.sum(), 1) for m, g in a.groupby(a.index.month)}); a.to_pickle(OUT / "wk_mean30.pkl")
aw = X.mean(axis=1); print("  Jan-Jun:", np.round(st(aw[~h2]), 2), {m: round(100 * g.sum(), 1) for m, g in aw[~h2].groupby(aw[~h2].index.month)})
r = []
for by in range(1, 11):
    out = []
    for m in range(7, 13):
        z = X[X.index.month < m]; s = (z.mean() / z.std()).sort_values(ascending=False); out.append(X.loc[X.index.month == m, s.index[by - 1]])
    r.append(round(st(pd.concat(out))[0], 1))
print("chain if the 1st..10th best past version is taken each month:", r)
def full(**kw):
    DD = {}
    for rel, x, ex in itertools.product([0, 1], [.015, .02, .03, .04, .06], EXH): DD[rel, x, ex] = daily(run(rel, x, ex, **kw), kw.get("slots", 10))
    c, pk = chain(DD); m = pd.DataFrame(DD).mean(axis=1)[h2]; return c, m
for nm, kw in [("cost 0.30% a side", dict(cost=.003)), ("cost 0.50% a side", dict(cost=.005)), ("one hour late", dict(delay=1)), ("volume >= $5m", dict(minq=5e6)), ("volume >= $20m", dict(minq=2e7))]:
    c, m = full(**kw); print(f"{nm:20s} chain {np.round(st(c), 2)} mean30 {np.round(st(m), 2)}")
t = pd.read_pickle(OUT / "wk_tr.pkl"); g = t.groupby("wk").agg(n=("r", "size"), long=("side", lambda x: (x > 0).sum()), pnl=("r", lambda x: round(10 * x.sum(), 1))); print(g.assign(wk=g.index.strftime("%m-%d")).set_index("wk").T.to_string())
print("top names", (t.groupby("s").r.sum() * 10).nlargest(6).round(1).to_dict(), "worst", (t.groupby("s").r.sum() * 10).nsmallest(4).round(1).to_dict(), "entry-hour $ quartiles", t.qh.quantile([.1, .25, .5]).round(-3).tolist())
