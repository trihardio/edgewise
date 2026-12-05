"""Training-only calibration: short / long on young coins (spot age a..b), perp exists, percent stop, time exit."""
import sys, itertools
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, pandas as pd
import lib, sim
P = sim.Panel()
c = P.X["c"]
def tr_ok(i, hold):
    end = min(pd.Timestamp("2022-07-01", tz="UTC"), pd.Timestamp("2022-08-01", tz="UTC") - pd.Timedelta(days=max(30, hold)))
    return P.t.iloc[i] < end
epoch_end = lambda hold: (min(pd.Timestamp("2022-07-01", tz="UTC"), pd.Timestamp("2022-08-01", tz="UTC") - pd.Timedelta(days=max(30, hold))) - pd.Timestamp("1970-01-01", tz="UTC")).days
rows=[]
for side, (a,w), stp, hold in itertools.product((-1,1), [(1,0),(1,2),(2,3),(3,4),(5,5),(8,7),(15,15),(30,30),(60,60)], (0.15,0.3,0.5), (3,7,14,30)):
    m = (P.age>=a)&(P.age<=a+w)&P.perp_ok&(P.day<epoch_end(hold))
    sig = np.flatnonzero(m)
    dist = stp*c_ if False else None
    dist = np.asarray(stp)*P.X["c"]
    r = sim.simulate(P, sig, side, dist, hold)
    rf = sim.simulate(P, sig, side, dist, hold, real_funding=True)
    n=len(r["r"])
    if n>=25: rows.append((side,a,a+w,stp,hold,n,r["r"].mean(),rf["r"].mean(),(r["r"]>0).mean()))
D=pd.DataFrame(rows,columns=["side","a","b","stop","hold","n","R","R_realfund","win"])
print(D.sort_values("R",ascending=False).head(15).round(3).to_string())
print(D.groupby("side").R.describe().round(3))
