"""Grain flow plus round 20's two other parts (gas tightness, share leads), sizes and yearly choice by round 20's own code, crops replaced by the feed without a key. Nothing is written to round 20."""
import sys; from pathlib import Path
H = Path(__file__).parent; M = H.parents[1] / "round20/macro_new"; sys.path[:0] = [str(M)]
import pandas as pd, numpy as np, base as B; B.log = lambda *a, **k: None
pd.DataFrame.to_parquet = lambda *a, **k: None                       # the old modules save as they load
import phys as Y
F = {k: v.astype(float) for k, v in pd.read_pickle(H / "data/crops.pkl").items()}; S = Y.sources()
b = B.book(["CORN", "SOYBEAN", "WHEAT", "REDWHEAT", "SOYMEAL", "SOYOIL"], "1994"); P = Y.futures(b)
six = {k: f.assign(SOYMEAL=f["SOYBEAN"], SOYOIL=f["SOYBEAN"]).reindex(P.R.index) / 6 for k, f in F.items() if "SOYBEAN" in f}
S["grain"] = (P, six, 1998); print({k: (len(v[1]), v[2]) for k, v in S.items()})
yr = lambda y: " ".join(f"{str(a)[2:]}:{100 * ((1 + g).prod() - 1):.0f}" for a, g in y.groupby(y.index.year)); out = {}
for n, k in {"grain, 1x": dict(only=["grain"], cap=1.), "grain + leads, 1x": dict(only=["grain", "leads"], cap=1.), "grain + leads + gas, 1x": dict(only=["grain", "leads", "gas"], cap=1.), "grain + leads + gas, 10% risk": dict(only=["grain", "leads", "gas"]), "the same, 20% risk, at most 3x": dict(only=["grain", "leads", "gas"], tgt=.2, cap=3.), "old crops + leads + gas, 1x": dict(only=["crops", "leads", "gas"], cap=1.), "a week later, 1x": dict(only=["grain", "leads", "gas"], cap=1., lag=7), "best tenth, 1x": dict(only=["grain", "leads", "gas"], cap=1., frac=10), "no choice, 1x": dict(only=["grain", "leads", "gas"], cap=1., frac=1)}.items():
    pay, g, o = Y.build(S, **k); d = pay(1); y = d.sum(axis=1); y2 = pay(2).sum(axis=1); out[n] = y; e = y.groupby(y.index.year).sum()
    print(f"{n:32s}", dict(zip(("cagr", "vol", "sr", "dd"), np.round(Y.st(y), 2).tolist())), "2x", round(B.sr(y2), 2), "no best year", round(B.sr(y[y.index.year != e.idxmax()]), 2), "| 98-09", round(B.sr(y[:"2009"]), 2), "10-17", round(B.sr(y["2010":"2017"]), 2), "18-26", round(B.sr(y["2018":]), 2), "23-26", round(B.sr(y["2023":]), 2), "gross", round(g.mean(), 2), "\n   ", yr(y), flush=True)
    if n == "grain + leads + gas, 1x": print("    parts together", d["2015":].corr().round(2).to_dict(), {c: round(B.sr(d[c]["2023":]), 2) for c in d}); y.rename("ret").rename_axis("date").to_csv(H / "returns_physical_keyless.csv")
pd.to_pickle(out, H / "data/combo.pkl")
