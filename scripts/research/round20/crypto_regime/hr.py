"""Hourly pieces from the statarb lab's panel (read only): point-in-time universe, market factor, forward returns at real opens."""
import sys
import numpy as np, pandas as pd
from lib import *
sys.path.insert(0, str(ME.parent / "statarb"))
import core as C
UF = D / "hr_uni80.npy"
def uni80():
    """Top 80 by 14-day volume, 30 days old, no memecoins (1% slippage a side)."""
    if not UF.exists(): np.save(UF, C.uni(80) & (C.C.cls.to_numpy() != "meme")[:, None])
    return np.load(UF)
def market():
    """hourly: mean return of the universe, share of coins up, number of coins, bitcoin return."""
    f = D / "hr_mk.parquet"
    if not f.exists():
        U = uni80(); c = C.L("close", "r"); s, n, up = np.zeros(C.T), np.zeros(C.T), np.zeros(C.T)
        for i in range(C.N):
            if not U[i].any(): continue
            x = np.asarray(c[i], float); r = np.full(C.T, np.nan); r[1:] = x[1:] / x[:-1] - 1
            ok = np.repeat(U[i], 24)[:C.T] & np.isfinite(r); s[ok] += np.clip(r[ok], -.5, 1); n[ok] += 1; up[ok] += r[ok] > 0
        b = np.asarray(c[C.BTC], float); br = np.r_[np.nan, b[1:] / b[:-1] - 1]
        pd.DataFrame(dict(mk=s / np.maximum(n, 1), up=up / np.maximum(n, 1), n=n, btc=br), C.idx).to_parquet(f)
    return pd.read_parquet(f)
