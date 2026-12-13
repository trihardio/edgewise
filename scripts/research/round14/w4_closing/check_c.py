"""Sanity check of entry C (design only): does a stop that starts at minute 1 instead of minute 0 change the verdict?"""
import pickle, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import core
from core import exit_path, tick
pool = pickle.load(open(core.WORK / "pool.pkl", "rb"))
t = pd.read_parquet(core.WORK / "trades.parquet")
t = t[(t.date <= core.DESIGN_END) & t.cell.str.startswith("C_")]
for cell, g in t.groupby("cell"):
    r0, r1, gp, move = [], [], [], []
    for row in g.itertuples():
        p = pool[(row.code, row.date)]
        dn = {k: p[k].astype(float) for k in ("open", "high", "low", "close")}
        fill, stop, tgt = row.fill, row.stop, row.target
        ex1, why1, _ = exit_path([(dn, 1, p["s1_end"], p["arb"])], fill, stop, tgt, False)
        r1.append((ex1 - fill - (core.BUY * fill + core.SELL * ex1)) / (fill - stop))
        r0.append(row.R)
        move.append(100 * (dn["close"][p["s1_end"]] - dn["open"][0]) / dn["open"][0])
    print(cell, "n", len(g), "meanR minute-0 stop", round(np.mean(r0), 3), "stop from minute 1", round(np.mean(r1), 3),
          "mean open->s1 close %", round(np.mean(move), 3), "share stop-in-minute-0", round(float((g.why == 'stop').mean()), 2))
