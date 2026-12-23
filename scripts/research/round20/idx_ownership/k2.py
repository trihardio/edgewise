"""Books on the ownership-change model (refit every January on earlier months only)."""
import sys, numpy as np, pandas as pd, panel, lib
from t1 import *
s = pd.read_parquet(panel.D/"ml1.parquet"); days = C.index; W_ = lambda k: s[k].unstack().reindex(columns=C.columns)["2020-06":].reindex(days).ffill(limit=25); F, M, u = ingredients(); r = lambda x: x.where(u).rank(axis=1, pct=True); rows = []; st = "2020-08-05"; g = tide > .6
A = r(W_("own chg|60|0.1")); B = r(W_("own chg|60|1.0")); L = r(W_("own lvl|60|1.0"))
for nm, x in {"chg.1": A, "chg1": B, "chg avg": A+B, "chg avg x mom": r(A+B)*M, "chg avg x flow x mom": r(A+B)*F*M, "chg avg x flow": r(A+B)*F}.items():
    for gn, gg in {"": None, "|tide": g}.items():
        for n, e in ((10, 20), (15, 60), (20, 20), (20, 60)): lib.run(m, x, f"k2 {nm}{gn}|{n}|{e}", rows, n=n, every=e, start=st, gate=gg)
print(pd.DataFrame(rows).to_string(index=False)); print("EW", lib.stat(m["mkt"][st:]))
