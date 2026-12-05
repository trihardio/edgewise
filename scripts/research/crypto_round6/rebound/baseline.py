from __future__ import annotations
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib, sim, evalr
from calibrate import v2_signals

P = sim.Panel()
sd = np.abs(P.X["close"] - P.X["low"] + 0.5 * P.X["atr14"])
xl = P.X["close"] >= P.X["sma20"]
man = {"partials": [{"at_r": 1.5, "pct": 30}], "lock": [{"at_r": 1.5, "to_r": 0.25}, {"at_r": 3, "to_r": 1.5}]}
sig = v2_signals(P)
for plain in (False, True):
    for cm in (1.0, 2.0):
        tr = sim.simulate(P, sig, sd, xl, 20, None if plain else man, None, None, cm)
        i = tr["i"]
        for uni in ("top40", "top100", "top150", "perp"):
            for win in ("train", "val"):
                m = P.X[uni][i] & evalr.window_mask(P, win)[i]
                b = evalr.basic(tr["r"][m], P.day[i][m])
                yrs = (4.9 if win == "train" else 1.92)
                print("plain" if plain else "v2   ", f"{cm:.0f}x", uni, win, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in b.items()}, "per_yr", round(b["n"]/yrs, 1))
