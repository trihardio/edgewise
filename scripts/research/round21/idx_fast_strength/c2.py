"""Fast voters: 20-session strength rules with a trailing exit, each on its own account; every January the 40 with the best Sharpe on earlier years vote on one account's targets.
Then: does it help the Vote Book as a third family? Trials are logged."""
from fs import *; import itertools, time, zlib
C, U, tk = m("C"), m("U"), m("tick"); S = roll_rank(pd.Series(BR).rolling(5).mean()); r20 = lagk(20); hi = np.asarray(m("hi")); p20 = prank(r20); r5 = m("r5")
SC = {"r20": p20, "smooth": prank(pd.DataFrame(r20).rolling(5, min_periods=3).mean().to_numpy("float32")), "vol": prank(r20 / (m("vol60") + 1e-6)), "mix": prank(np.nanmean(np.stack([p20, prank(hi), prank(lagk(60))]), 0)), "r40": prank(lagk(40)), "r10": prank(lagk(10))}
week = ((np.arange(T) - at("2010-01-04")) % 5 == 0)[:, None]
GRID = list(itertools.product(SC, (.8, .9), ("high", "high, low tick", "mild high"), (0., .4, .6), (2., 2.5, 3.), (5, 10, 15, 20), ("w", "d")))
size = lambda: np.broadcast_to(np.clip(.75 + 2 * (BR - .4), .75, 1.25).astype("float32")[:, None], (T, N))
def sl(v, sized=False, key=None):
    sc, q, ent, thr, tm, K, wk = v; p = SC[sc]; e = {"high": hi > .95, "high, low tick": (hi > .95) & (np.asarray(tk) < .007), "mild high": hi > .85}[ent]
    s = U & (p > q) & e & (S >= thr)[:, None] & (C > m("ma50"))
    if wk == "w": s = s & week
    return sleeve(np.where(s, p if key is None else key, np.nan).astype("float32"), exitf(tm, None), K, 1., 5., mult=size() if sized else None)
nm = lambda v: "|".join(map(str, v))
def table(k=1.):
    f = D / f"c2_{k:g}.parquet"
    if not f.exists(): pd.DataFrame({nm(v): run([sl(v)], start="2006-06-01", k=k, rate=KW["rate"]).astype("float32") for v in GRID}).to_parquet(f)
    return pd.read_parquet(f).astype("float64")
def pick(R, M=40, y0=2011):
    E = R.sub(bl.reindex(R.index), axis=0); return {y: list((lambda x: (x.mean() / x.std()).nlargest(M).index)(E[E.index.year < y])) for y in range(y0, 2027)}
def votes(pk, k=1., sized=True, key=None):
    W = np.zeros((T, N), "float32"); M = len(next(iter(pk.values())))
    for v in GRID:
        yr = [y for y, q in pk.items() if nm(v) in q]
        if not yr: continue
        w = np.zeros((T, N), "float32"); run([sl(v, sized, key)], start="2006-06-01", k=k, rate=KW["rate"], wout=w); z = np.isin(YR, yr); W[z] += w[z] / M
    return W
def targets(W, x=1.25, fl=.01): W = np.where(W < fl, 0, W); return (W * np.minimum(x, 1 / np.maximum(W.sum(1), .01))[:, None]).astype("float32")
if __name__ == "__main__":
    t = time.time(); R = table(); print(R.shape, round(time.time() - t), "s"); r0 = Q(W0)["2011":]
    pk = pick(R); X = R["2011":]; e = X.sub(bl.reindex(X.index), axis=0); sh = e.mean() / e.std() * 243 ** .5; q = sh.index.to_series().str.split("|", expand=True)
    for i, n in enumerate("score rank entry state trail names day".split()): print(n, {a: (round(float(b), 2), round(float(X.apply(cagr).groupby(q[i]).median()[a]))) for a, b in sh.groupby(q[i]).median().items()})
    print("median corr with the Vote Book", round(X.corrwith(r0).median(), 2)); log("c2", len(GRID), "fast voters: score, rank, entry, state, trail, names, day")
    V = votes(pk); np.save(D / "V_fast.npy", V)
    for fl in (.005, .01, .015): line(f"fast vote book, floor {fl}", Q(targets(V, 1.25, fl))["2011":], r0, fl == .01)
    rf = Q(targets(V))["2011":]; print("corr with the Vote Book", round(rf.corr(r0), 2)); line("  2x costs", Q(targets(V), k=2.)["2011":])
    for f in (.15, .25, .35, .5):
        W = (1 - f) * np.minimum(W0, .1) + f * targets(V); W = (W * np.minimum(1, 1 / np.maximum(W.sum(1), .01))[:, None]).astype("float32"); r = Q(W)["2011":]; line(f"Vote Book {1 - f:.0%} + fast {f:.0%}, one account", r, r0, f == .25); line(f"   the same, two accounts", (1 - f) * r0 + f * rf, r0)
    log("c2", 11, "fast vote book: floor, and joined with the Vote Book")
