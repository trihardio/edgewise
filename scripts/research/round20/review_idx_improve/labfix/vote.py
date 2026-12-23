"""Votes. Each January the best M versions of a book (Sharpe on earlier years only) become voters for the year; each voter keeps its own paper account; a stock's
target weight is the average weight the voters hold. One real account follows the targets (runw)."""
from roll import *; from ex import LOG, csv
_w = {}
def voters(b, M, keep=None, how="sharpe", tag="1"): return {y: list(scores(b, y, tag, keep, how).index[:M]) if (grid(b, tag).index.year < y).sum() > 200 else [name(v) for v in GR[b] if (keep is None or KEEP[keep](list(map(str, v))))] for y in YRS}
def votes(b, M=15, keep=None, how="sharpe", size=True, cap=1e8, k=1., tag="1", start="2009-12-01", vs=None):
    key = (b, M, keep, how, bool(size), cap, k, tag)
    if key in _w and vs is None: return _w[key]
    W = np.zeros((T, N), "float32"); V = voters(b, M, keep, how, tag) if vs is None else vs
    for n in sorted({x for y, q in V.items() if y <= YR[-1] for x in q}):
        sc = np.array([(1. / len(V[y]) if n in V[y] else 0.) if y in V else 0. for y in YR]); s = ver(b, n); run([w(s, 1., mult=sized(s) if size else s["mult"])], start=start, cap=cap, k=k, wout=W, wscale=sc)
    _w[key] = W; return W
def eventW(K=20, P="Pg", H="H10", cap=1e8, k=1.):
    key = ("E", K, P, H, cap, k)
    if key not in _w: W = np.zeros((T, N), "float32"); run(event(P, H, K), start="2022-01-01", cap=cap, k=k, wout=W); _w[key] = W
    return _w[key]
half = lambda q: cagr(q) / dd(q) if len(q) > 200 else np.nan
def fin(W, n=8, frm="2011", caps=(1e8, 1e9), tag="", S="", quiet=False, start="2010-01-01", band=.01, minw=.005, **kw):
    kw = {"rate": RP, **kw}; out = []
    for c in caps:
        f = lambda **q: run([], W=W, start=start, cap=c, band=band, minw=minw, **kw, **q)[frm:]; r = f(); v = np.median([[cagr(q), q.mean() / q.std() * 243 ** .5, dd(q), cagr(q) / dd(q), cagr(q) / ulcer(q), half(q[:"2018"]), half(q["2019":])] for q in (f(pskip=.15, seed=s + 1) for s in range(n))], 0); out.append((r, v))
        with open(LOG, "a", newline="") as h: csv.writer(h).writerow([S, tag, f"{c:.0e}", frm, *(round(float(x), 3) for x in (cagr(r), r.mean() / r.std() * 243 ** .5, dd(r), cagr(r) / dd(r), *v))])
    if not quiet: print(f"{tag:38s}" + " || ".join(f"{cagr(r):5.1f} {r.mean() / r.std() * 243 ** .5:.2f} {dd(r):4.1f} {cagr(r) / dd(r):.2f} | med {v[0]:5.1f} {v[1]:.2f} {v[2]:4.1f} {v[3]:.2f} upi {v[4]:.1f} h1 {v[5]:.2f} h2 {v[6]:.2f}" for r, v in out), flush=True)
    return out[0][0]
