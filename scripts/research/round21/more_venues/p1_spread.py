"""Part 1b. Same coin on two perp exchanges: long where funding is low, short where it is high, no spot held. 72 settings, yearly choice. Usage: p1_spread.py name ..."""
import sys, time
import p1lib as pl
import pandas as pd
cc = pl.cc; V5 = ("bn", "by", "hl", "gp", "mx")
print(pl.load(("gp", "mx"), wide=True)); pl.long_perps(V5); L5 = tuple("L_" + v for v in V5)
SETS = {"spread5": {}, "spread5_2x": dict(mult=2), "spread5_late": dict(lag=1), "spread5_cap33": dict(xcap={"*": .33}), "mixed": dict(sv=("spot", "gs", "bs") + L5), "mixed_cap33": dict(sv=("spot", "gs", "bs") + L5, xcap={"*": .33}),
        "mixed_2x": dict(sv=("spot", "gs", "bs") + L5, mult=2), "spread_old": dict(v=("bn", "by", "hl"))}
for n in sys.argv[1:]:
    k = dict(SETS[n]); t = time.time(); v = k.pop("v", V5); sv = k.pop("sv", tuple("L_" + x for x in v)); xc = k.pop("xcap", None); out = {}
    for N in (7, 14, 30):
        pl.pay(V5, N, k.get("lag", 0)); pre = cc.prep(N, sv=sv, pv=v, **k); cd = {h: pl.cands(pre, h) for h in (10, 20, 40)}
        for g in pl.GRID: out[(N, *g)] = pl.run(pre, cd[g[1]], *g, xcap=xc)
    G = pd.DataFrame(out); r, p = pl.chain(G); pd.to_pickle(dict(G=G, r=r, pick=p), pl.D / f"c_{n}.pkl"); print(pl.line(n, r), "| 2027", p[2027], round(time.time() - t), "s", flush=True)
