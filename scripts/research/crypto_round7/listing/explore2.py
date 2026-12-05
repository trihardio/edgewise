"""Descriptive event study (TRAINING entries only): gross return from open of age-e bar to open of age-(e+h) bar."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, pandas as pd
import lib, panel
P = panel.load_panel()
TR = pd.Timestamp("2022-07-01", tz="UTC") - pd.Timedelta("30D")
bo = lib.load("BTCUSDT")["open"]
rows = []
for (s, k), g in P.groupby(["sym", "seg"]):
    o = g["o"].to_numpy(); t = g.index
    b = bo.reindex(t).to_numpy()
    for e in (1, 2, 3, 5, 7, 10, 14, 21, 30, 45, 60, 90, 120, 180, 270):
        for h in (1, 3, 7, 14, 30, 60):
            if e + h < len(g) and t[e] < TR:
                rows.append((s, e, h, np.log(o[e + h] / o[e]), np.log(b[e + h] / b[e]) if np.isfinite(b[e + h]) and np.isfinite(b[e]) else np.nan, t[e]))
E = pd.DataFrame(rows, columns=["sym", "e", "h", "r", "rb", "t"])
E["ex"] = E.r - E.rb
for h in (1, 7, 30):
    pv = E[E.h == h].groupby("e").agg(n=("r", "size"), mean=("r", "mean"), med=("r", "median"), ex=("ex", "mean"), win=("r", lambda x: (x > 0).mean())).round(3)
    print(f"--- hold {h}d: log return from open of age e (training entries) ---")
    print(pv.T.to_string())
