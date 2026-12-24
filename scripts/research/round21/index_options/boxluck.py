"""The box 'VIX below its own middle, stock correlation not low': random timing on short VIX futures, and the S&P 500 in the same box before 2006 (years never used to find it)."""
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from vxbox import *
def srn(x): return x.mean() / x.std() * 252 ** .5
g = np.random.default_rng(3); rows = []
def shift_test(w, y, cost, a, b, n=1500):
    i = P.loc[a:b].index; w, y = w.reindex(i).to_numpy(float), y.reindex(i).to_numpy(float); N = len(w)
    f = lambda v: srn(np.r_[0, 0, v[:-2]] * y - np.abs(np.diff(np.r_[0, 0, v[:-2]], prepend=0)) * cost)
    r = f(w); z = np.array([f(np.roll(w, g.integers(250, N - 250))) for _ in range(n)]); return round(r, 2), round(float(np.median(z)), 2), round(float((z >= r).mean()), 3), round(float(w.mean()), 2)
print("box | instrument | years | Sharpe, median of random timings, share as good, share of days on")
for c, a, b in (("RC21", .5, .3), ("RC63", .5, .3), ("RC21", .5, .5), ("COR3M", .5, .3), ("COR1M", .7, .5)):
    w = ((kv < a) & (K[c] > b)).astype(float)
    for nm, y, cost, eras in (("short VX", -P.vx.fillna(0) * Z - .0001 * Z, .0003, (("2006-09", "2012"), ("2013", "2018"), ("2019", "2026"), ("2006-09", "2026"))), ("S&P", ex.fillna(0), .0005, (("1991", "2000"), ("2001", "2008"), ("2009", "2018"), ("2019", "2026"), ("1991", "2008")))):
        for e in eras:
            if c[0] == "C" and e[0] < "2006": continue
            print(c, a, b, "|", nm, "|", e, shift_test(w, y, cost, *e))
