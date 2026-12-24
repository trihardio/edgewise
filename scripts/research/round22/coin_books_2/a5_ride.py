"""Let positions run: trade a coin only when it has grown or shrunk past a share of its target. One table a book."""
from books import *
for b in sys.argv[1].split(","):
    B = load(b); R = {}
    def go(nm, base=None, **kw): x, tn = ride(B, **kw); R[nm] = x; line(f"{b} {nm}", x, R.get(base), tn)
    go("own costs", side=B["side0"], band=B["band"]); go("live", band=B["band"]); go("live 2x", band=B["band"], k=2)
    INF = 1e9
    for nm, kw in {"band .2%": dict(band=.002), "band .1%": dict(band=.001), "band .5%": dict(band=.005), "winners to 1.5x": dict(hi=1.5), "winners to 3x": dict(hi=3), "all free": dict(lo=0, hi=INF), "losers left .5": dict(lo=.5), "zone .8-1.25": dict(lo=.8, hi=1.25), "zone .67-1.5": dict(lo=.67, hi=1.5), "zone .5-2": dict(lo=.5, hi=2), "zone .33-3": dict(lo=.33, hi=3),
                   "long 0.5-3, short .8-1.2": dict(lo=.5, hi=3, slo=.8, shi=1.2), "short .5-3, long .8-1.2": dict(lo=.8, hi=1.2, slo=.5, shi=3), "long .5-3, short .5-1": dict(lo=.5, hi=3, slo=.5, shi=1.), "zone .5-1 (trim winners)": dict(lo=.5, hi=1.)}.items(): go(nm, "live", **kw)
    go("cost band 3", "live", bj=B["side"] / .0015 * .001); go("cost band 2x", "live", bj=B["side"] / .0015 * .002); go("cost band, zone", "live", bj=B["side"] / .0015 * .001, lo=.8, hi=1.25)
    me = B["side"] > .01; W0 = np.where(me, 0, B["W"]); lg, sg = (np.maximum(B["W"] * s, 0).sum(1, keepdims=True) / np.maximum(np.maximum(W0 * s, 0).sum(1, keepdims=True), 1e-9) for s in (1, -1)); W0 = np.where(W0 > 0, W0 * np.minimum(lg, 2), W0 * np.minimum(sg, 2))
    go("no memecoins", "live", W=W0, band=B["band"]); go("no memecoins, own costs", "own costs", W=W0, side=B["side0"], band=B["band"]); go("no memecoins 2x", "live 2x", W=W0, band=B["band"], k=2)
    pd.DataFrame(R).to_parquet(ME / f"data/a5_{b}.parquet")
