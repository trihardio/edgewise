"""Treasury sends: does a coin fall after its own treasury shrinks? Value dated day d is used from 00:00 of d+2 (snapshot time unknown, so a full extra day)."""
import numpy as np
import pandas as pd

from ev import D, market, panel, tstat

R = pd.read_parquet(D / "treasury_own.parquet")
R["day"] = pd.to_datetime(R.t, unit="s").dt.normalize()
q = R.groupby(["day", "coin"]).qty.last().unstack().resample("D").last().ffill(limit=5)
o, f, v = panel()
r, liq, m = market(o, f, v, 1e6)
x = r.sub(m, axis=0)
d1 = lambda y: (1 + y.fillna(0)).groupby(y.index.normalize()).prod() - 1
X = d1(x[[c for c in q.columns if c in x]])
X = X.where(o[X.columns].groupby(o.index.normalize()).count() > 0)
q = q[X.columns]
print("coins", q.shape[1], "from", q.dropna(how="all").index[0].date())
for n in (1, 7, 30):
    c = q / q.shift(n) - 1
    for lo, hi, nm in ((-.9, -.02, "shrank over 2%"), (-.02, -.002, "shrank 0.2-2%"), (-.002, .002, "same"), (.002, 9, "grew")):
        s = (c > lo) & (c <= hi)
        new = s & ~s.shift(1, fill_value=False) if nm != "same" else s
        out = []
        for h in (1, 7, 30):
            F = np.log1p(X).rolling(h).sum().shift(-h - 1)  # days d+2 .. d+1+h
            y = F.where(new).stack()
            out.append("%+.2f%% (t %+.1f, n %d)" % tstat(y, pd.Series(y.index.get_level_values(0), y.index))[:3])
        print(f"{n:2d}d change, {nm:15s}", " | ".join(out))
# book: short what shrank over 30 days, long what did not, daily, 0.15% a side on turnover
for n in (7, 30, 90):
    for cut in (.002, .02):
        c = q / q.shift(n) - 1
        a = (c < -cut).astype(float)
        b = (c >= -cut).astype(float)
        w = (b.div(b.sum(axis=1), axis=0) - a.div(a.sum(axis=1), axis=0)).where((a.sum(axis=1) >= 3), 0).fillna(0).shift(2) / 2
        w = w.reindex(X.index).fillna(0)
        p = (w * X.fillna(0)).sum(axis=1) - (w - w.shift(1).fillna(0)).abs().sum(axis=1) * .0015
        p = p[p.index >= "2023-04-01"]
        print("book", n, cut, "CAGR %.1f%% Sharpe %.2f" % (((1 + p).prod() ** (365 / len(p)) - 1) * 100, p.mean() / p.std() * 365 ** .5), {k: round(z * 100) for k, z in ((1 + p).groupby(p.index.year).prod() - 1).items()})
