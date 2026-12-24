"""Gap analysis and break tests on rebuild_v2."""
import numpy as np, pandas as pd
from rebuild_v2 import *
q = pd.read_pickle(D / "v2.pkl"); S = np.load(D / "S_v2.npy"); W, C, x, b, fut, cal, meta, al, close = (q[k] for k in "W C x b fut cal meta al close".split())
L = D.parent.parent / "index_options"; lw = pd.read_csv(L / "data/weight_published.csv", index_col=0, parse_dates=True).iloc[:, 0]; l = pd.read_csv(L / "returns_calm_not_asleep.csv", index_col=0, parse_dates=True)["ret"]
mw = W.round(1); ax = account(lw.reindex(cal), fut, close, cal)[0]
print("lab weights, my account:", st(ax[:l.index[-1]], b), "corr", round(ax.corr(l), 5)); j = pd.concat([mw, lw], axis=1).dropna()["2010":]; j.columns = ["me", "lab"]
print("weights: mean", j.mean().round(3).to_dict(), "corr", round(j.corr().iloc[0, 1], 3), "same", round((j.me.round(1) == j.lab.round(1)).mean(), 3), "max gap", round((j.me - j.lab).abs().max(), 2))
for y in (2015, 2018, 2020): d = (x - l).dropna()[str(y)]; print(y, "biggest gap days", {str(k.date()): (round(v * 100, 2), round(mw.shift(2)[k], 1), round(lw.shift(2)[k], 1)) for k, v in d.loc[d.abs().nlargest(4).index].items()})
p = pd.read_parquet(L / "data/panel.parquet", columns=["vx"])["vx"]; k = pd.concat([p, fut], axis=1).dropna()["2006-09":]; print("futures series corr with lab", round(k.corr().iloc[0, 1], 4), "ann mean", (k.mean() * 252).round(3).tolist())
sv = close["SVXY"].pct_change(fill_method=None); print("SVXY vs futures: beta before/after Feb 2018", [round(sv[a:z].cov(fut[a:z]) / fut[a:z].var(), 2) for a, z in (("2011-10-05", "2018-02-02"), ("2018-03-01", "2026"))])
# S&P at the same volatility and alpha
spt = close["^SP500TR"].reindex(cal).pct_change(fill_method=None)["2010":]; e = x - b; s = spt - b
for a in ("2010", "2019"):
    z = b[a:] + s[a:] * x[a:].std() / spt[a:].std(); print("S&P same vol", a, st(z, b))
def reg(y, X):
    X = np.column_stack([np.ones(len(y))] + X); bt, *_ = np.linalg.lstsq(X, y, rcond=None); u = y - X @ bt; XX = np.linalg.inv(X.T @ X); G = X * u[:, None]; M = G.T @ G
    for i in range(1, 11): g = G[i:].T @ G[:-i]; M += (1 - i / 11) * (g + g.T)
    V = XX @ M @ XX; return f"alpha {bt[0]*25200:.2f}%/yr t {bt[0]/V[0,0]**.5:.2f} betas {bt[1:].round(2)}"
sh = -fut.reindex(x.index).fillna(0).values
print("vs S&P:", reg(e.values, [s.values])); print("vs S&P and always-short VIX futures:", reg(e.values, [s.values, sh]))
c1 = account(pd.Series(1., cal), fut, close, cal, size=.5)[0]; g = x.std() / c1.std(); c1 = account(pd.Series(1., cal), fut, close, cal, size=.5 * g, rnd=False)[0]; print("always short VIX at same vol", st(c1, b), "| since 2019", st(c1["2019":], b))
# spells
h = mw.shift(2)["2010":]; on = h > 0; sp = e.groupby((~on).cumsum()[on]).sum(); print("spells", len(sp), "win", round(100 * (sp > 0).mean(), 1), "best5", round(sp.nlargest(5).sum() / sp.sum(), 2), "days on", int(on.sum()), "worst day", round(100 * x.min(), 1), "max w", h.max())
# future data: scramble after a date, weights before must not move
i = cal.searchsorted(pd.Timestamp("2019-07-15")); f2 = fut.copy(); f2[f2.index >= cal[i]] = np.random.default_rng(1).normal(0, .05, (f2.index >= cal[i]).sum()); S2 = S.copy(); S2[i:] = np.random.default_rng(2).integers(-1, 2, S2[i:].shape)
print("weights before cut unchanged:", np.allclose(choose(S2, al, f2, cal)[0].values[:i], W.values[:i]))
for d in (8, 15, 22): print("refit day", d, st(account(choose(S, al, fut, cal, day=d)[0], fut, close, cal)[0], b))
for t in (.005, .01, .05, .1, .25): print("keep", t, st(account(choose(S, al, fut, cal, top=t)[0], fut, close, cal)[0], b))
for a in ("2007-09-01", "2008-01-01"): print("select from", a, st(account(choose(S, al, fut, cal, start=a)[0], fut, close, cal)[0], b))
u = np.array([m[1] in ("s21", "s63") for m in meta]); print("sector correlation only", st(account(choose(S[:, u], al[u], fut, cal)[0], fut, close, cal)[0], b))
# VIX key alone: 4 windows x 10 bounds x 2 sides, same procedure
_, adj, cb = raw(); V = ranks(cb["VIX"].reindex(cal)); one = []
for w in V.values():
    for t in (.3, .4, .5, .6, .7):
        for up in (0, 1):
            with np.errstate(invalid="ignore"): on1 = ((w > t) if up else (w <= t)) & np.isfinite(w)
            one += [(on1 * z).astype("int8") for z in (-1, 1)]
O = np.array(one).T; a80 = np.repeat(np.datetime64("1990-01-01"), 80)
for t in (.025, .05, .1):
    y1 = account(choose(O, a80, fut, cal, top=t)[0], fut, close, cal)[0]; r1 = x.std() / y1.std(); y1 = b + (y1 - b) * r1; d = (x - y1); print(f"VIX alone keep {t}", st(y1, b), "| second key adds %/yr", round(d.mean() * 25200, 2), "t", round(d.mean() / d.std() * len(d) ** .5, 2))
x.rename("ret").rename_axis("date").to_csv(D.parent / "returns_calm_not_asleep_rebuild_v2.csv")
