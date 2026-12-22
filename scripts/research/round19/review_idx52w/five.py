"""How much of each headline depends on the picking rule: same chains, different yearly pick, lab grid and mine."""
import pandas as pd, numpy as np; from chain import *
L = ME.parent / "idx52w/data"
def lab(t): r = pd.read_parquet(L / f"{t}_ret.parquet"); i = pd.read_parquet(L / f"{t}_inv.parquet").mean(); return r, i
def mine(t): return pd.read_parquet(ME / f"data/{t}.parquet")[:"2026-12-21"], pd.read_csv(ME / f"data/{t}_inv.csv", index_col=0).iloc[:, 0]
for src, (r, i) in (("lab", lab("g4")), ("mine", mine("m4"))):
    for nm, c in (("five+pyr", [x for x in r.columns if "|N5|py|" in x]), ("ten, no pyr", [x for x in r.columns if "|N10|p0|" in x])):
        print(src, nm, len(c), {k: tuple(float(v) for v in m(roll(r[c], i, **kw)[0])) for k, kw in {"plateau": dict(how="plateau"), "best1": dict(K=1), "best10": dict(K=10), "all averaged": dict(K=len(c))}.items()})
        q = [m(r[x]["2011":]) for x in c]; print("   single versions 2011 on: median cagr, sharpe, dd", np.median(q, 0).round(2).tolist())
