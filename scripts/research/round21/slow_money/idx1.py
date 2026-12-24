"""IDX dividend and calm stocks, chosen each quarter: does the basket beat picks of the same kind of stock without the yield?"""
import itertools

import numpy as np
import pandas as pd
from eng import ME, stats, years

m = pd.read_pickle(ME.parents[1] / "round19/idx52w/data/panel.pkl")
C, RAW, V, D, X = m["C"], m["R"], m["V"], m["D"], m["X"]
print("D units: median D/R where D>0", float((D / RAW).where(D > 0).stack().median()), "count by year",
      (D > 0).sum(axis=1).groupby(D.index.year).sum().to_dict())
days = C.index
ret = C.ffill().pct_change(fill_method=None).clip(-.5, 1.).fillna(0).astype("float32")
traded = (V > 0) & C.notna()
val60 = (RAW * V).where(traded, 0).rolling(60).mean()
act = traded.rolling(120).mean()
dy = (D / RAW.where(RAW > 0)).fillna(0).clip(upper=.3)
y1 = dy.rolling(252, min_periods=200).sum()
y3 = np.minimum(np.minimum(y1, dy.shift(252).rolling(252, min_periods=200).sum()), dy.shift(504).rolling(252, min_periods=200).sum())  # worst of three years
vol = ret.rolling(120).std()
cl = C.ffill()
mom = cl.shift(21) / cl.shift(252) - 1
p = np.asarray(RAW.ffill())
tick = np.select([p < 200, p < 500, p < 2000, p < 5000], [1, 2, 5, 10], 25) / np.where(p > 0, p, np.nan)
tick = pd.DataFrame(np.minimum(np.nan_to_num(tick, nan=.02), .05), days, C.columns)
mo = days.to_period("M")
me = np.flatnonzero(np.r_[mo[1:] != mo[:-1], False])
me = me[(days[me] >= "2002-12-01")]
rk = lambda f, u: f.where(u).rank(axis=1, pct=True)


def score(name, u, i):
    z = lambda f: f.iloc[i].where(u).rank(pct=True)
    if name == "yield":
        return z(y1).where(y1.iloc[i] > 0)
    if name == "steady":
        return z(y3).where(y3.iloc[i] > 0)
    if name == "yield+calm":
        return (z(y1) + z(-vol)).where(y1.iloc[i] > 0)
    if name == "yield+mom":
        return (z(y1) + z(mom)).where(y1.iloc[i] > 0)
    if name == "calm":
        return z(-vol)
    if name == "mom":
        return z(mom)
    return z(val60) * 0 + np.random.rand(len(u))


def book(name, topliq, n, every, seed=0, costx=1.):
    np.random.seed(seed)
    out, held = np.zeros(len(days)), pd.Series(0., C.columns)
    for k, i in enumerate(me):
        b = me[k + 1] + 1 if k + 1 < len(me) else len(days) - 1
        if i + 1 >= len(days):
            break
        if k % every == 0:
            ok = traded.iloc[i] & (act.iloc[i] > .9) & (RAW.iloc[i] >= 60)
            liq = val60.iloc[i].where(ok).rank(ascending=False)
            u = liq <= topliq
            if name == "all":
                pick = u[u].index
            else:
                pick = score(name, u, i).dropna().nlargest(n).index
            pick = [s for s in pick if traded[s].iloc[i + 1]]
            w = pd.Series(0., C.columns)
            w[pick] = 1 / max(len(pick), n if name != "all" else 1)
            ch = w - held
            out[i + 1] -= costx * (ch.clip(lower=0) @ (.0015 + tick.iloc[i + 1]) - ch.clip(upper=0) @ (.0025 + tick.iloc[i + 1]))
            held = w
        g = (1 + ret.iloc[i + 2:b + 1]).cumprod()
        v = g @ held + 1 - held.sum()
        out[i + 2:b + 1] += v.to_numpy() / np.r_[1, v.to_numpy()[:-1]] - 1
        held = held * g.iloc[-1] / v.iloc[-1] if len(g) else held
    return pd.Series(out, days)[days >= days[me[0]]]


if __name__ == "__main__":
    ix = X.pct_change().fillna(0).loc[days[me[0]]:]
    rows, keep = [], {}
    f = lambda r: stats(r)
    print("IHSG price", {k: round(v, 1) for k, v in f(ix).items()})
    for liq, n, ev in ((100, 20, 3), (60, 15, 3), (150, 30, 3), (100, 20, 1), (100, 20, 12)):
        for s in ("yield", "steady", "yield+calm", "yield+mom", "calm", "mom", "all"):
            r = book(s, liq, n, ev)
            keep[f"{s}|{liq}|{n}|{ev}"] = r
            a = r[r.index.year < 2015]
            b = r[(r.index.year >= 2015) & (r.index.year < 2020)]
            c = r[r.index.year >= 2020]
            rows.append([s, liq, n, ev, *(round(f(q)[k], 1) for q in (r, a, b, c) for k in ("cagr", "dd"))])
    t = pd.DataFrame(rows, columns="rule liq n every cagr dd c03_14 d c15_19 d c20_26 d".split())
    print(t.to_string(index=False))
    pd.DataFrame(keep).to_parquet(ME / "data/idx_books.parquet")
    for q in (ix[ix.index.year < 2015], ix[(ix.index.year >= 2015) & (ix.index.year < 2020)], ix[ix.index.year >= 2020]):
        print("IHSG", {k: round(v, 1) for k, v in f(q).items()})
