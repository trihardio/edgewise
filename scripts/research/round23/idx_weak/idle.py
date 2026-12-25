"""Where the idle rupiah of the Vote Book (one session sooner) should wait: rupiah bills, dollar bills, gold, or half gold half dollars. Rupiah and dollar results, 2011 to 2026. The sleeve follows the idle share with a 15-point band and pays 0.5% a side
(rupiah to a dollar or gold token on an Indonesian exchange: 0.1% fee, 0.21% sales tax, spread)."""
from recovery import *
s = setup(); fills(s, "mean"); V = np.load(s.path / "W5i.npy").astype("float64"); z = s.account(V, band=.01); r, inv = z["ret"], pd.Series(z["inv"], s.days); y0 = "2011"
q = pd.read_parquet(RR / "round21/slow_money/data/rets.parquet"); q.index = pd.DatetimeIndex(q.index).tz_localize(None).as_unit("ns"); q = q[["GLD", "IDR", "cash"]]["2009":].fillna(0)
print("source by year: rupiah per dollar change", (100 * ((1 + q.IDR).groupby(q.index.year).prod() - 1)).round(0).astype(int).to_dict(), "gold", (100 * ((1 + q.GLD).groupby(q.index.year).prod() - 1)).round(0).astype(int).to_dict(), "worst rupiah day", q.IDR.min().round(3), q.IDR.max().round(3), flush=True)
def on(x): c = (1 + x).cumprod(); c = c.reindex(c.index.union(s.days)).ffill().reindex(s.days); return (c / c.shift(1) - 1).fillna(0)
import inspect; idr = on(q.IDR); sgn = 1 if idr["2013"].sum() > 0 else -1; idr = sgn * idr; gold = (1 + on(q.GLD)) * (1 + idr) - 1; usd = (1 + on(q.cash)) * (1 + idr) - 1; rate = s.ser(s.rate)
A = {"rupiah bills": rate, "dollar bills": usd, "gold": gold, "half gold, half dollars": (gold + usd) / 2}; weak = pd.Series(s.br_ < .4, s.days)
def sleeve(x, when, cost=.005, band=.15):
    out = np.zeros(s.T); w = 0.; idle = (1 - inv).clip(0, 1).to_numpy(); fr = idle * when.to_numpy(); X = (x - rate).to_numpy()
    for t in range(1, s.T):                               # idle share seen at the close of t-1, held during t; never more than what is idle
        n = w if abs(fr[t - 1] - w) < band and w <= idle[t - 1] + .02 else fr[t - 1]; out[t] = n * X[t] - abs(n - w) * cost; w = n
    return s.ser(out)
allw = pd.Series(True, s.days); R = {}; usdret = lambda k: (1 + k) / (1 + idr) - 1
print("idle share of the book by year", (1 - inv)[y0:].groupby(inv[y0:].index.year).mean().round(2).to_dict()); st0 = lambda x: x
for cur, f in (("rupiah", lambda k: k), ("dollars", usdret)):
    b = f(r); print("==", cur); line("Vote Book, rupiah bills", b, None, y0)
    for n, x in list(A.items())[1:]:
        for m, w in (("always", allw), ("breadth under 40%", weak)):
            for c in (.005, .015): k = f(r + sleeve(x, w, c)); line(f"{n}, {m}, {100 * c}% a side", k, b, y0, years=c == .005); R[(cur, n, m, c)] = k
pd.DataFrame({" | ".join(map(str, k)): v for k, v in R.items()}).to_parquet(ME / "data/idle.parquet")
for n, x in A.items(): line(f"{n} alone, in rupiah", x, None, y0)
g = (1 + r[y0:]).groupby([r[y0:].index.year, r[y0:].index.month]).prod() - 1; h = {n: (1 + x[y0:]).groupby([x[y0:].index.year, x[y0:].index.month]).prod() - 1 for n, x in A.items()}
print("months the Vote Book lost:", int((g < 0).sum()), {n: round(100 * float(v[g < 0].mean()), 2) for n, v in h.items()}, "all months", {n: round(100 * float(v.mean()), 2) for n, v in h.items()})
