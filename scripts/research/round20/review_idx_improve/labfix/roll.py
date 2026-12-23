"""The yearly choice. Each January every version of a book is scored on earlier years only; a pick then drives the sleeve for the year. The account is one
and the same all the way: a change of rule is traded order by order, never spliced from two return series."""
import os; from g1 import *; from facts import *; from parkd import parked
np.seterr(all="ignore"); FN = dict(L=Lv, N=Nv, T=Tv); GR = dict(L=LG, N=NG, T=TG); YRS = range(2010, 2028); _g, _s, _p = {}, {}, {}
RP = parked()["rp"]; BR = np.nan_to_num(m("br")); SIZE = ones(np.clip(.5 + 4 * (BR - .4), .5, 1.5)[:, None])
def grid(b, tag="1"):
    if (b, tag) not in _g: _g[b, tag] = pd.read_parquet(ME / f"data/{os.environ.get('GT', 'g')}_{b}_{tag}.parquet").astype("float64")
    return _g[b, tag]
def slots(v): return int(v[2] if len(v) == 6 else v[1])
KEEP = {"7-10": lambda v: 7 <= slots(v) <= 10, "3": lambda v: slots(v) == 3, "7+": lambda v: slots(v) >= 7}
def scores(b, y, tag="1", keep=None, how="plateau"):
    """Marks known on 1 January of y. plateau: the sum over settings of the mean trailing Sharpe of all versions sharing that setting, so a lucky corner cannot win."""
    k = (b, y, tag, how, keep)
    if k not in _p:
        G = grid(b, tag); c = [q for q in G if keep is None or KEEP[keep](q.split("|"))]; x = G.loc[G.index.year < y, c]; s = x.mean() / x.std()
        if how == "plateau": P = pd.DataFrame([q.split("|") for q in c], index=c); s = sum(s.groupby(P[i]).transform("mean") for i in P)
        elif how == "mar": s = pd.Series({q: cagr(x[q]) / (dd(x[q]) + 5) for q in c})
        _p[k] = s.sort_values(ascending=False, kind="stable")
    return _p[k]
def ver(b, n):
    if (b, n) not in _s: v = next(x for x in GR[b] if name(x) == n); _s[b, n] = FN[b](v)
    return _s[b, n]
def picks(b, keep=None, tag="1", how="plateau", rank=0):
    """In a year with no history (the nets in 2010) the middle setting stands in; that year only feeds later choices."""
    return {y: scores(b, y, tag, keep, how).index[rank] if (grid(b, tag).index.year < y).sum() > 200 else "neta|10|4.0|br4" for y in YRS}
def rolled(b, keep=None, tag="1", how="plateau", rank=0, wt=1., mult=None):
    """One sleeve whose rule changes each January."""
    pk = picks(b, keep, tag, how, rank); sc = np.full((T, N), np.nan, "float32"); ex = np.zeros((T, N), "uint8"); K, stp, tc = np.zeros(T, "int32"), np.zeros(T), np.zeros(T); mu = None
    for y in [y for y in YRS if y <= YR[-1]]:
        v = ver(b, pk[y]); r = YR == y; sc[r] = v["score"][r]; ex[r] = v["ex"][r]; K[r] = v["K"]; stp[r] = v["stop"]; tc[r] = v["tcap"]
        if v["mult"] is not None: mu = np.ones((T, N), "float32") if mu is None else mu; mu[r] = v["mult"][r]
    s = sleeve(sc, ex, K, wt, stp, tcap=tc, mult=mult if mu is None else mu if mult is None else mu * mult); s["picks"] = pk; return s
w = lambda s, x, **k: {**s, "wt": x, **k}
sized = lambda s, z=None: SIZE if s["mult"] is None else SIZE * s["mult"]
