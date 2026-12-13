"""F3 causality: for three coin-hours in the panel, recompute R4, R24, beta, residual std and last funding from data
truncated at the decision time (hour h's close) and compare with the panel. The cross-sectional parts use column h
only (dispersion) or a shift(1) window (its 80th percentile), so they cannot see later hours."""
from __future__ import annotations

import numpy as np
import pandas as pd

import common as C
import fam3

if __name__ == "__main__":
    syms, P = fam3.panel()
    G = fam3.grid()
    out = []
    for sym, when in (("SOLUSDT", "2021-05-19 14:00"), ("DOGEUSDT", "2022-06-13 03:00"), ("AXSUSDT", "2021-07-20 09:00")):
        i = syms.index(sym)
        h = G.get_loc(pd.Timestamp(when, tz="UTC"))
        T = G[h] + pd.Timedelta("1h")  # decision time
        raw = C.load1h
        C.load1h = lambda s: (lambda x: None if x is None else x[x.index < T])(raw(s))
        C.btc1h.cache_clear()
        try:
            a = fam3.coin_arrays(sym, full=False)
        finally:
            C.load1h = raw
            C.btc1h.cache_clear()
        lc = np.log(a["c"].astype(float))
        vals = {"r4": lc[h] - lc[h - 4], "r24": lc[h] - lc[h - 24], "beta": a["beta"][h], "sres": a["sres"][h]}
        same = all(np.isclose(float(P[k][i, h]), float(v), rtol=1e-5) for k, v in vals.items())
        fs = C.funding(sym)
        ts, cum = fs
        j = np.searchsorted(ts, T.value, side="right") - 1
        fsame = np.isclose(float(P["fund"][i, h]), float(np.diff(cum)[j]), rtol=1e-5)
        out.append(f"{sym} {when}: panel equals truncated recompute={same}, funding={fsame} -> {'PASS' if same and fsame else 'FAIL'}")
    print("\n".join(out))
    with open(C.OUT / "causality.txt", "a") as f:
        f.write("\n".join(out) + "\n")
