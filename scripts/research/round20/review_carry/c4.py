import sys; sys.path.insert(0, "scripts/research/round20/review_carry")
import cc, numpy as np, pandas as pd
def show(coin,a,b,sv=("spot","gs","bs"),pv=("bn","by")):
    c=cc.C.index(coin)
    for d in pd.date_range(a,b,tz="UTC"):
        i=cc.IDX.get_loc(d); print(coin,d.date(),*[f"{v} "+"/".join(f"{cc.S[v][f][i,c]:.6g}" for f in "oc") for v in sv],*[f"{v} "+"/".join(f"{cc.P[v][f][i,c]:.6g}" for f in "ohcf") for v in pv])
show("LINA","2025-03-24","2025-03-30"); show("RVV","2026-02-05","2026-02-13"); show("AIA","2025-11-04","2025-11-08"); show("O","2026-12-17","2026-12-20")
