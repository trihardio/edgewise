"""Rolling proof of the whole procedure. Every January, from earlier years only: (1) choose the voters inside each family, (2) choose how the votes become one book
(family weights, sizing, least target, trading band, how much idle money is used) from 288 versions, and average the targets of the best 20. One account trades it all."""
from hedge import *; import itertools
MIX = {"L.5 N.5": (.5, .5, 0), "L.35 N.65": (.35, .65, 0), "L.65 N.35": (.65, .35, 0), "L.4 N.4 T.2": (.4, .4, .2), "L1": (1, 0, 0), "N1": (0, 1, 0)}
OV = list(itertools.product(MIX, ("flat", "sized"), (.005, .015, .025), (1., 1.5), (.01, .02), (1., .1)))
_u = {}
def raw(mix, sz, how="sharpe", cap=1e8, k=1.):
    a = MIX[mix]; W = np.zeros((T, N), "float32")
    for b, M, x in zip("LNT", (40, 30, 15), a):
        if x: W += x * votes(b, M, how=how, size=sz == "sized", tag="2" if k == 2 else "1", k=k)
    return W
def target(v, **q):
    """The overlay's own target weights, before the account's band: small targets dropped, the rest grossed up into idle money, a stock capped."""
    mix, sz, mn, gr, bd, cp = v; W = raw(mix, sz, **q); W = np.where(W < mn, 0, W); W = np.minimum(W, cp); return (W * np.minimum(gr, 1 / np.maximum(W.sum(1), .01))[:, None]).astype("float32")
def table(k=1., cap=1e8, tag="ov"):
    f = ME / f"data/{tag}_{k:g}_{cap:.0e}.parquet"
    if not f.exists(): pd.DataFrame({name(v): run([], W=target(v, k=k), rate=RP, minw=.004, band=v[4], cap=cap, k=k).astype("float32") for v in OV}).to_parquet(f)
    return pd.read_parquet(f).astype("float64")
def mark(x, how):
    if how == "sharpe": return x.mean() / x.std()
    e = (1 + x).cumprod(); d = -(e / e.cummax().clip(lower=1) - 1).min() * 100; c = 100 * (e.iloc[-1] ** (243 / len(x)) - 1); return c / (d + 5)
def choose(R, how="mar", M=20, sub=None):
    c = [q for q in R if sub is None or sub(q)]; return {y: list(mark(R.loc[R.index.year < y, c], how).sort_values(ascending=False, kind="stable").index[:M]) for y in range(2011, 2028)}
def book(pk, k=1.):
    """Targets of the chosen overlays averaged, year by year."""
    W = np.zeros((T, N), "float32"); by = {name(v): v for v in OV}
    for n in sorted({x for q in pk.values() for x in q}):
        yrs = [y for y, q in pk.items() if n in q and y <= YR[-1]]; 
        if yrs: r = np.isin(YR, yrs); V = target(by[n], k=k); W[r] += V[r] / len(pk[yrs[0]])
    return W
def full(tag, r, y=True):
    show(tag, r, y); yy = years(r); b = max(yy, key=yy.get); z = lambda bad: st(r[~r.index.year.isin(bad)]); print(f"{'':10s} without {b}: {z([b])['cagr']:.1f}%, without 2021 and 2025: {z([2021, 2025])['cagr']:.1f}%; 2011-18 MAR {half(r[:'2018']):.2f}, 2019-26 {half(r['2019':]):.2f}; 2020-26 {st(r['2020':])['cagr']:.1f}% fall {dd(r['2020':]):.1f}; December 2026 {100 * ((1 + r['2026-12']).prod() - 1):+.1f}%", flush=True)
