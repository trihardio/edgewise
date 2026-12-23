"""Shared pieces: hourly panel [coin, hour], point-in-time universe per day, daily-updated betas, hourly residuals."""
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent; D = HERE/"data"
idx = pd.date_range("2019-12-01", "2026-12-01", freq="h", inclusive="left", tz="UTC"); T = len(idx); ND = T//24
days = idx[::24]; YR = np.asarray(idx.year); DYR = np.asarray(days.year)
C = pd.read_csv(D/"coins.csv"); N = len(C); SYM = C.symbol.to_numpy(); BTC = int(np.flatnonzero(SYM == "BTCUSDT")[0]); ETH = int(np.flatnonzero(SYM == "ETHUSDT")[0])
COST = (C.fee + C.slip).to_numpy(np.float32)          # taker, a side
def L(f, mm=None): return np.load(D/f"{f}.npy", mmap_mode=mm)
def save(f, a): np.save(D/f"{f}.npy", a.astype(np.float32) if a.dtype != bool else a)
def rsum(x, w):
    """Rolling sum over the last w columns, NaN counted as 0."""
    c = np.cumsum(np.nan_to_num(x), axis=1, dtype=np.float64); o = c.copy(); o[:, w:] -= c[:, :-w]; return o
def fwd(x, h):
    """x[t+1+h]/x[t+1]-1 for open prices: enter at the open after bar t closes, leave h hours later."""
    o = np.full(x.shape, np.nan, np.float32); o[:, :-(h+1)] = x[:, h+1:]/x[:, 1:-h]-1; return o
def uni(top, age=30, minqv=2e6):
    """[coin, day] tradable during day d: rank of the 14-day median daily volume up to d-1, at least `age` days of bars, live at d's open."""
    q = L("dqv"); f = pd.DataFrame(q.T); med = f.rolling(14, min_periods=10).median().shift(1).to_numpy().T
    n = np.cumsum(q > 0, axis=1); n = np.concatenate([np.zeros((N, 1)), n[:, :-1]], 1); live = np.isfinite(L("dopen"))
    med = np.where(live & (n >= age) & (med >= minqv), med, np.nan); rk = pd.DataFrame(-med).rank(axis=0).to_numpy(); return rk <= top
