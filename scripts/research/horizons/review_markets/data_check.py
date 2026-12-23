"""Bars by year for every market in the study: missing sessions, unchanged closes, spike-and-back days, biggest moves."""
from pathlib import Path

import numpy as np
import pandas as pd

R = Path(__file__).resolve().parents[4]
px = pd.read_parquet(R / "data/cache/brief/week_daily.parquet")
G = ("ES NQ RTY STOXX50 NIKKEI HSI IHSG EEM US10Y DXY EURUSD USDJPY USDIDR XAU XAG COPPER WTI BTC ETH SOL "
     "DAX FTSE KOSPI NIFTY SHANGHAI BRENT NATGAS US3M US5Y US30Y GBPUSD AUDUSD USDCNY VIX").split()


def yy(d):
    return ",".join(f"{str(y)[2:]}:{int(v)}" for y, v in d.items())


for k in G:
    s = px[k].dropna()
    r = s.diff() if k[:2] == "US" and k[2].isdigit() else np.log(s).diff()
    n = s.groupby(s.index.year).size()
    full = 350 if k in ("BTC", "ETH", "SOL") else 238
    flat = (s.diff() == 0).groupby(s.index.year).sum()
    sd = r.rolling(250, min_periods=60).std().shift(2)
    sb = (r + r.shift(1)).abs().lt(.25 * r.abs()) & (r.abs() > 5 * sd) & (r.shift(1).abs() > 5 * sd)
    wk = (s.index.dayofweek >= 5).sum() if full == 238 else 0
    gap = pd.Series(s.index).diff().dt.days
    print(k, s.index[0].date(), s.index[-1].date(), "| few", yy(n[(n < full) & (n.index > n.index[0]) & (n.index < 2026)]),
          "| flat>5%", yy(flat[flat > .05 * n]), "| back", ",".join(f"{d:%y%m%d}" for d in s.index[sb]), "| max",
          ",".join(f"{d:%y%m%d}:{r[d]:.2f}" for d in r.abs().nlargest(3).index), "| gap", int(gap.max()), f"{s.index[int(gap.idxmax())]:%y%m%d}", "wkend", wk)
