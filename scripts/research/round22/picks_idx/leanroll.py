"""Rolling proof for exactly what newrank.py ships: the form of the rank (which scores, how strict the cut, which stocks) is chosen each January on finished results only, from lean forms alone.
   -> data/rolling_lean.npy (days x 3), leanroll.csv; also the new three by breadth."""
import sys; sys.argv = ["final.py", "order"]
from final import *
import itertools
KS = {"six": SIX, "n+v+ret": ["n", "v", "ret"], "n+v+ret+up": ["n", "v", "ret", "up"], "n+v": ["n", "v"], "learned four": SIX[2:], "ret+rank": ["ret", "rank"], "n": ["n"], "ret": ["ret"], "top": ["top"], "rank": ["rank"], "up": ["up"]}
CUTS = (.9, .95, .975, None); POOLS = {"all": L, "list": L & M["listed"], "5bn": L & (nz(M["v20"]) >= 5e9)}
def form(ks, c):
    if c: return six(c, ks)[1]
    s = [nz(M["v"] if q == "v" else SC[q]) for q in ks]; return np.where(L & np.isfinite(SC["ret"]), sum(s) / len(s), np.nan)
V = list(itertools.product(KS, CUTS, POOLS)); O = np.empty((len(V), T - T0, 3), "int16")
for q in range(0, len(V), len(POOLS)):
    s = form(KS[V[q][0]], V[q][1])
    for b, p in enumerate(POOLS): O[q + b] = top(s, POOLS[p])
out = np.stack([np.stack([res(o.astype(int), M[f"f{h}"]) for h in HS]) for o in O]); rows = []; a_ = {h: res(APP, M[f"f{h}"]) for h in HS}; chain.Y0 = 2015
print("versions", len(V))
for K in (1, 10, 30):
    P = chain.pick_versions(out, K); o = np.full((T - T0, 3), -1); mean = form(SIX, None)
    for Y, vs in P.items():
        k = np.flatnonzero(YR == Y); W = np.zeros((len(k), N), "float32")
        for v in vs:
            for c in range(3): t = O[v][k, c]; r = np.flatnonzero(t >= 0); W[r, t[r]] += 1
        o[k] = top(np.where(W > 0, W + .5 * nz(mean[k]), np.nan), W > 0)                                    # most votes first, the mean of the six scores breaks ties
    if K == 1: print({Y: V[p[0]] for Y, p in P.items()})
    np.save(D / f"rolling_lean_{K}.npy", o); rows += [row(f"lean, {K} chosen each January", o, h, a_[h]) for h in HS] + [row(f"lean, {K} chosen, 2x costs", o, 20, res(APP, M["f20_2x"]), "_2x")]
r = pd.DataFrame(rows); r.to_csv(D / "leanroll.csv", index=False)
for q in r.itertuples(): print(f"{q.name:34} h{q.h} mean {q.mean:+.2f} med {q.med:+.2f} up {q.up:.1f} t {q.t:.1f} over app {q.vs_old:+.2f} t {q.t_old:.1f} exbest {q.exbest:+.2f} years up {q.years_up} | {q.years}")
o = np.load(D / "rolling_lean_30.npy"); k = YR >= 2015; al = np.array([np.nanmean(np.where(L[d], M["f20"][d], np.nan)) if np.isfinite(M["f20"][d][L[d]]).any() else np.nan for d in range(T - T0)])
x, y = res(o, M["f20"]), a_[20]
for lo, hi in ((0, .2), (.2, .3), (.3, .4), (.4, .5), (.5, .6), (.6, 1.01)): m = k & (M["breadth"] >= lo) & (M["breadth"] < hi) & np.isfinite(x) & np.isfinite(y); print(f"breadth {lo}-{hi}: days {m.sum()} months {len(set(MO[m]))} new {100 * x[m].mean():+.2f} app {100 * y[m].mean():+.2f} every liquid stock {100 * np.nanmean(al[m]):+.2f}")
z = pd.DataFrame(dict(m=MO, x=x, y=y, a=al))[k].dropna().groupby("m").mean(); print("months", len(z), "new over app in", round(100 * (z.x > z.y).mean()), "% of months, over the average stock in", round(100 * (z.x > z.a).mean()), "%, t over the average stock", round(float((z.x - z.a).mean() / (z.x - z.a).std() * len(z) ** .5), 1), "worst month", (100 * z.x.min()).round(1))
