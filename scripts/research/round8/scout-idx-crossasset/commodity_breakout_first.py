"""Round 8 scout, design dates only (no pre-2018 bar, warm-up inside the window). Idea: buy the basket when the COMMODITY breaks out before the stocks do.
Event = first session (>=20 sessions after the last) where the commodity (bars <= D-1) closes at a 120-session high AND the basket index is >3% below its own 120-session high.
One parameter set, not tuned. Output: event count by year and mean basket return over the next 5 and 20 sessions (close(D) -> close(D+k)), plus baseline mean of every date."""
import numpy as np, pandas as pd
from pathlib import Path
import sys; sys.path.insert(0, str(Path(__file__).parent))
from lead_lag_design import ld, basket, asof_prior, BASK
for b, tk in [("coal","MTF=F"),("coal","WHC.AX"),("gold","GC=F"),("cpo","CPO=F"),("nickel","NICK.L"),("oilgas","BZ=F")]:
    r, n = basket(BASK[b]); r = r.dropna(); D = r.index; cum = (1 + r).cumprod()
    own_dd = cum / cum.rolling(120).max() - 1
    px = ld(tk); newhi = (px >= px.rolling(120).max()).astype(float)
    nh = asof_prior(newhi, D, 1)
    ev = (nh == 1) & (own_dd < -0.03)
    last, keep = -99, []
    for i, (d, e) in enumerate(ev.items()):
        if e and i - last >= 20: keep.append(d); last = i
        elif e: last = i if False else last
    f5 = pd.Series(cum.shift(-5).values / cum.values - 1, index=D); f20 = pd.Series(cum.shift(-20).values / cum.values - 1, index=D)
    k = pd.Index(keep); yrs = pd.Series(k.year).value_counts().sort_index().to_dict()
    print(f"{b:6}{tk:8} events={len(k):2} by year {yrs} | next5 {100*f5.reindex(k).mean():+.2f}% (base {100*f5.mean():+.2f}%) | next20 {100*f20.reindex(k).mean():+.2f}% (base {100*f20.mean():+.2f}%) n20={f20.reindex(k).notna().sum()}")
