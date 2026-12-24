"""Part 1. Luck check of the capped carry book: every coin gets the funding signal of another coin (one fixed shuffle a run), real prices, funding and costs."""
import numpy as np
import p1lib as pl
cc = pl.cc; pl.load(()); rng = np.random.default_rng(3); XC = {"*": .33, "BIN": 9.}; G = (10, 20, .5, True)
sig, ok, cst = cc.prep(14, sv=("spot", "gs", "bs"), pv=("bn", "by", "hl"))
go = lambda s: pl.run((s, ok, cst), pl.cands((s, ok, cst), 20), *G, xcap=XC, t0="2021-01-01")
own = go(sig); print(pl.line("own signal, one setting", own)); S = []
for i in range(40):
    p = rng.permutation(len(cc.C)); S.append(float(cc.stats(go({k: np.where(np.isfinite(v), np.nan_to_num(v[:, p]), np.nan) for k, v in sig.items()}), 0)[0]["xs"]))
print("40 shuffles, a year over T-bills: mean", round(np.mean(S), 1), "best", round(max(S), 1), "| own", float(cc.stats(own, 0)[0]["xs"]))
