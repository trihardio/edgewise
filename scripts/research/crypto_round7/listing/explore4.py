import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, pandas as pd
import lib, sim
P = sim.Panel()
dd = np.diff(P.day); same = P.seg[1:]==P.seg[:-1]
print("monotone", bool((dd[same]==1).mean()), (dd[same]>0).all(), "fund rows", np.isfinite(P.fc).mean().round(3), "perp_ok", P.perp_ok.mean().round(3))
print(P.df.loc[P.sym=="ARBUSDT"].head(2)[["time","age"]].to_string(), P.age_p[P.sym=="ARBUSDT"][:3], P.fc[P.sym=="ARBUSDT"][:5])
