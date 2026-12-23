"""Rolling proof, final form. Every January, from earlier years only: (1) the voters inside each family (best 40 of 864 Leaders rules, best 30 of 60 neural rules, best
15 of 72 trend rules, by Sharpe), (2) how the votes become one book: 320 versions of family mix, sizing by breadth, a losing voter's half vote, a cap on the book's own risk,
use of idle money. The targets of the 20 best versions (return a year over worst fall + 5 points) are averaged and one account trades them."""
from hedge import *; import itertools
MIX = {"L.5 N.5": (.5, .5, 0), "L.35 N.65": (.35, .65, 0), "L.65 N.35": (.65, .35, 0), "L.4 N.4 T.2": (.4, .4, .2), "L1": (1, 0, 0), "N1": (0, 1, 0)}; FM = (("L", 40), ("N", 30), ("T", 15))
OV = [v for v in itertools.product(MIX, ("flat", "sized"), ("full", "half8"), ("none", "20d16", "20d20", "60d16", "60d20"), (1., 1.5))]
_q = {}
def fam(b, M, sz, brk, k=1., cap=1e8, vs=None, sub=None, seedfn=None):
    """Average weights of a family's voters. brk half8: a voter more than 8% under its own one-year peak has half a vote until it recovers."""
    key = (b, M, sz, brk, k, cap)
    if key in _q and vs is None and seedfn is None: return _q[key]
    W = np.zeros((T, N), "float32"); V = vs or voters(b, M, tag="2" if k == 2 else "1")
    for n in sorted({x for y, q in V.items() if y <= YR[-1] for x in q}):
        s = ver(b, n); s = seedfn(s, n) if seedfn else s; sl = [w(s, 1., mult=sized(s) if sz == "sized" else s["mult"])]; z = np.array([(1. / len(V[y]) if n in V.get(y, []) else 0.) for y in YR])
        if brk == "half8": e = np.ones(T); a = at("2009-12-01"); e[a:] = (1 + run(sl, start="2009-12-01", k=k, cap=cap)).cumprod().to_numpy(); z = z * np.where(e >= .92 * pd.Series(e).rolling(250, min_periods=1).max().to_numpy(), 1., .5)
        run(sl, start="2009-12-01", k=k, cap=cap, wout=W, wscale=z)
    if vs is None and seedfn is None: _q[key] = W
    return W
def risk(W, n):
    """The book's volatility a year if today's targets had been held for the last n sessions."""
    r = m("r"); v = np.full(T, np.nan)
    for t in range(at("2010-01-01"), T):
        j = np.where(W[t] > 0)[0]
        if len(j): v[t] = (np.asarray(r[t - n + 1:t + 1][:, j]) @ W[t, j]).std() * 243 ** .5
    return v
def base(mix, sz, brk, k=1., fams=None):
    W = sum(x * (fams or fam)(b, M, sz, brk, k) for (b, M), x in zip(FM, MIX[mix]) if x); return np.where(W < .015, 0, W).astype("float32")
def target(v, k=1., fams=None, cache={}):
    mix, sz, brk, rc, gr = v; key = (mix, sz, brk, k, id(fams)); 
    if key not in cache: 
        if len(cache) > 6: cache.clear()
        cache[key] = {"W": base(mix, sz, brk, k, fams)}
    c = cache[key]; W = c["W"]; W = W * np.minimum(gr, 1 / np.maximum(W.sum(1), .01))[:, None]
    if rc != "none":
        n, x = int(rc[:2]), int(rc[3:]) / 100
        if n not in c: c[n] = risk(c["W"], n)
        u = c[n] * np.minimum(gr, 1 / np.maximum(c["W"].sum(1), .01)); W = W * np.nan_to_num(np.minimum(1, x / np.maximum(u, 1e-6)), nan=1.)[:, None]
    return W.astype("float32")
KW = dict(rate=RP, minw=.004)
def table(k=1., cap=1e8, tag="ov2", fams=None, lag=0):
    f = ME / f"data/{tag}_{k:g}_{cap:.0e}_{lag}.parquet"
    if not f.exists(): pd.DataFrame({name(v): run([], W=target(v, k, fams), cap=cap, k=k, lag=lag, **KW).astype("float32") for v in OV}).to_parquet(f)
    return pd.read_parquet(f).astype("float64")
def mark(x, how="mar"):
    if how == "sharpe": return x.mean() / x.std()
    e = (1 + x).cumprod(); d = -(e / e.cummax().clip(lower=1) - 1).min() * 100; c = 100 * (e.iloc[-1] ** (243 / len(x)) - 1); return c / (d + 5)
def choose(R, how="mar", M=20, sub=None): c = [q for q in R if sub is None or sub(q)]; return {y: list(mark(R.loc[R.index.year < y, c], how).sort_values(ascending=False, kind="stable").index[:M]) for y in range(2011, 2028)}
def book(pk, k=1., fams=None):
    W = np.zeros((T, N), "float32")
    for v in OV:                                                            # in grid order, so each base is built once
        yrs = [y for y, q in pk.items() if name(v) in q and y <= YR[-1]]
        if yrs: r = np.isin(YR, yrs); W[r] += target(v, k, fams)[r] / len(pk[yrs[0]])
    return W
BL = pd.Series(RP, IDX)
def xs(r): b = BL.reindex(r.index); q = r - b; return dict(xsh=round(q.mean() / q.std() * 243 ** .5, 2), xmar=round((cagr(r) - cagr(b)) / dd(r), 2))
def full(tag, r, y=True):
    show(tag, r, y); yy = years(r); b = max(yy, key=yy.get); z = lambda bad: st(r[~r.index.year.isin(bad)]); print(f"{'':10s} over bills: Sharpe {xs(r)['xsh']:.2f}, return per fall {xs(r)['xmar']:.2f}; without {b}: {z([b])['cagr']:.1f}%, without 2021 and 2025: {z([2021, 2025])['cagr']:.1f}%; 2011-18 MAR {half(r[:'2018']):.2f}, 2019-26 {half(r['2019':]):.2f}; 2020-26 {st(r['2020':])['cagr']:.1f}% fall {dd(r['2020':]):.1f}; December 2026 {100 * ((1 + r['2026-12']).prod() - 1):+.1f}%", flush=True)
