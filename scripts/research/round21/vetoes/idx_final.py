"""Final veto lists inside the real slot rules. idx_final.py <book>: base, fixed lists and the rolling list, 1x and 2x costs, 60 random twins of the rolling and the short list."""
import sys, json, pathlib; sys.dont_write_bytecode = True
import numpy as np, pandas as pd
import idx_books as B
from idx_books import ME, F, PL, mask, st
b = sys.argv[1]; days, names, f = B.BOOKS[b](); days = pd.DatetimeIndex(days); P = {int(y): v for y, v in json.load(open(ME / "data/roll_picks.json")).items()}; yr = days.year.values
def M(L, G=F): o = np.zeros((len(days), len(names)), bool); [o.__ior__(mask(days, names, [k], G, n=n)) for k, n in L]; return o
LI = {"mission": [("dirsell", None), ("letE", None), ("hasE", None), ("msciout", None), ("join", None)], "E+joiners": [("letE", None), ("hasE", None), ("join", None)], "short list": [("dirsell", 20), ("letE", None), ("hasE", None), ("msciout", None), ("join", None)]}
def roll(G=F):
    o = np.zeros((len(days), len(names)), bool)
    for y, v in P.items(): L = [(x.split(" ")[0], int(x.split(" ")[1]) if " " in x else None) for x in v]; m = M(L, G); o[yr == y] = m[yr == y]
    return o
R = {}; ms = {n: M(L) for n, L in LI.items()} | {"rolling": roll()}
for c in (1., 2.):
    R[f"base|{c:.0f}"] = f(cost=c)
    for n, m in ms.items(): R[f"{n}|{c:.0f}"] = f(m, True, cost=c)
for k in range(60):
    G = F.copy(); G["code"] = PL[:, k]; G = G[G.code != ""]
    R[f"rolling|r{k}"] = f(roll(G), True); R[f"short list|r{k}"] = f(M(LI["short list"], G), True); R[f"E+joiners|r{k}"] = f(M(LI["E+joiners"], G), True)
pd.DataFrame(R).to_parquet(ME / f"data/idxf_{b}.parquet"); print(b, {k: round(st(v)["cagr"], 1) for k, v in R.items() if "|r" not in k})
