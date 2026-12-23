"""Pendle dollars once more: does wide spreading (20 to 40 names, sensible yields) beat Treasury bills? Same engine."""
import sys; sys.argv = ["p2.py", "usd"]
from p2 import *
TB = {2023: 5.1, 2024: 5.0, 2025: 4.2, 2026: 3.7}; res = []
for tmin, cap, N, floor in itertools.product((2e6, 5e6, 2e7), (.12, .2, .5), (20, 40), (.05, .07)):
    r, inv, log = sim(tmin=tmin, lo=20, hi=200, N=N, cap=cap, floor=floor, stop=.97); r = r + (1 - inv) * r.index.year.map(TB).values / 36500
    res.append(dict(tmin=tmin, cap=cap, N=N, floor=floor, inv=round(inv.mean(), 2), n=len(log), lose=sum(l[3] < -.02 for l in log), **st(r), **{str(k): round(100 * ((1 + g).prod() - 1), 1) for k, g in r.groupby(r.index.year)}, r=r.values))
R = pd.DataFrame(res); X = np.stack(R.r); print(R.drop(columns="r").to_string()); y = days.year.values; ch = []
for k in range(2024, 2027): tr = y < k; q = np.argmax(X[:, tr].mean(1) / X[:, tr].std(1)); ch.append(pd.Series(X[q][y == k], days[y == k]))
c = pd.concat(ch); print("rolling, idle cash in bills", st(c), {k: round(100 * ((1 + g).prod() - 1), 1) for k, g in c.groupby(c.index.year)}); a = pd.Series(X.mean(0), days)["2024":]; print("average", st(a), {k: round(100 * ((1 + g).prod() - 1), 1) for k, g in a.groupby(a.index.year)})
