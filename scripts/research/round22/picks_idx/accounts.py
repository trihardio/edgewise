"""The picks as one account of Rp 100m at 1x: twenty names of 5% each, a held name is not bought again, sold 20 sessions after the buy. Daily returns for the reviewer and for same.py.
   new = the rank form chosen each January from lean forms (leanroll.py), 2015 to 2026; app = the app's first three liquid picks, same simulator, same days."""
import sys; sys.argv = ["final.py", "order"]
from final import *
import book as K
NEWR = np.load(D / "rolling_lean_30.npy"); S = {}
def go(n, o, **kw): S[n] = K.run(o, start=2015, **{**dict(size=1 / 20, skip=True), **kw}); K.show(n, S[n]); return S[n]
a, b = go("new", NEWR), go("app's first three", APP)
go("new, 2x costs", NEWR, cx=2.); go("new, one day late", NEWR, delay=1); go("new, 10 names", NEWR, size=.1); go("new, 30 names", NEWR, size=1 / 30); go("new, one third of the days", NEWR, size=1 / 20, every=3)
for p in range(5): go(f"new, every 5th session, start {p}", NEWR, size=1 / 12, every=5, phase=p)
for h in (10, 40): go(f"new, held {h}", NEWR, h=h)
go("shipped form (six, 5%), hindsight", top(NEW, L)); go("new, Rp 1 bn", NEWR, cap=1e9)
for n, r in (("new_three", a), ("app_three", b)): r.rename("ret").rename_axis("date").to_csv(D / f"returns_{n}.csv")
x = pd.Series(np.load(D / "X.npy"), days).pct_change().reindex(a.index); print("correlation with IHSG", round(a.corr(x), 2), "beta", round(a.cov(x) / x.var(), 2), "IHSG price only a year", round(100 * ((1 + x).prod() ** (243 / len(x)) - 1), 1))
d = a - b; m = d.groupby(d.index.to_period("M")).sum(); print("new minus app, months: t", round(m.mean() / m.std() * len(m) ** .5, 1), "better in", round(100 * (m > 0).mean()), "% of", len(m))
w = a.rolling(1).sum(); q = K.stat(a); k = 100 * (1 - (1 + a).cumprod() / (1 + a).cumprod().cummax()); print("longest time under water, sessions", int((k > 0).groupby((k == 0).cumsum()).sum().max()), "since July 2026", round(100 * ((1 + a["2026-07":]).prod() - 1), 1), "app", round(100 * ((1 + b["2026-07":]).prod() - 1), 1))
