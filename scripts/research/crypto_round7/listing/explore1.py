import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib
import pandas as pd
L = lib.listings()
print(len(L), "pairs; perp", L.perp.notna().sum(), "; gone by cut", L.gone.sum())
L["fy"]=L["first"].dt.year
print(L.groupby("fy").agg(n=("sym","size"), perp=("perp",lambda s:s.notna().sum()), gone=("gone","sum")).T.to_string())
x=L[L.perp_first.notna()].copy()
x["lag"]=(x.perp_first-x["first"]).dt.days
print(x.lag.describe().round(0).to_dict())
print((x.lag<=7).sum(), (x.lag<=30).sum(), (x.lag>180).sum(), len(x))
