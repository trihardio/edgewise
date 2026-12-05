"""New market series for the trend search, registered as DSL functions at run time (src/ is not edited).

Exact causal definitions (daily bars, value at bar d is known at d's close, 00:00 UTC of d+1):

cbreadth(n)  crypto breadth: among the point-in-time top-100 members of d's month (by 30-day quote volume before the
             month's first day, crypto_pit_data rules) that have a daily bar on d and at least n bars of history,
             the share whose close on d is above their own n-day simple average of closes (ending on d). 0..1.
altbtc()     alt basket against BTC (log scale): cumulative sum over days of [equal-weight mean of the daily log
             returns close(d)/close(d-1) of d's month point-in-time top-40 members other than BTCUSDT that have bars on
             d and d-1] minus BTCUSDT's log return on d. Use as `altbtc() > sma(altbtc(), 50)` (alts outrunning BTC).
stable()     total USD-pegged stablecoin supply (DefiLlama stablecoincharts/all, totalCirculatingUSD.peggedUSD), the
             value dated d-1 (one day before the bar), so it is published before d's close. Use as roc(stable(), 30).

Bars: Binance spot archive (crypto_pit_data), cut before 2024-07-01 by common.safe_load.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

import common as C
from edgewise.strategies import expr

_CACHE = C.OUT / "market_series.parquet"


def build() -> pd.DataFrame:
    if _CACHE.exists():
        t = pd.read_parquet(_CACHE)
        assert t.index.max() < C.HOLD
        return t
    m100, m40 = C.members(100), C.members(40)
    closes = {s: C.safe_load(s, "1d")["close"] for s in sorted(set(C.ever(m100)) | set(C.ever(m40)) | {"BTCUSDT"})}
    CL = pd.DataFrame(closes).sort_index()
    days = CL.index
    month = days.strftime("%Y-%m")
    out = pd.DataFrame(index=days)
    for n in (20, 50, 100, 200):
        sma = CL.rolling(n, min_periods=n).mean()
        above, valid = (CL > sma), sma.notna() & CL.notna()
        num, den = np.zeros(len(days)), np.zeros(len(days))
        for m in np.unique(month):
            cols = [c for c in m100.get(m, []) if c in CL]
            rows = month == m
            num[rows] = (above.loc[rows, cols] & valid.loc[rows, cols]).sum(axis=1).to_numpy()
            den[rows] = valid.loc[rows, cols].sum(axis=1).to_numpy()
        out[f"brd{n}"] = np.where(den >= 10, num / np.maximum(den, 1), np.nan)
    lr = np.log(CL / CL.shift(1))
    alt = np.full(len(days), np.nan)
    for m in np.unique(month):
        cols = [c for c in m40.get(m, []) if c in CL and c != "BTCUSDT"]
        rows = month == m
        alt[rows] = lr.loc[rows, cols].mean(axis=1).to_numpy()
    rel = pd.Series(alt, index=days) - lr["BTCUSDT"]
    out["altbtc"] = rel.fillna(0).cumsum().where(pd.Series(alt, index=days).notna().cummax())
    st = pd.read_csv(C.OUT / "stablecoins_cut.csv", index_col=0, parse_dates=True)["usd"]
    st.index = pd.to_datetime(st.index, utc=True).normalize()
    assert st.index.max() < C.HOLD
    out["stable"] = st.reindex(days - pd.Timedelta("1D")).to_numpy()  # value dated the day before the bar
    assert out.index.max() < C.HOLD
    out.to_parquet(_CACHE)
    return out


TAB = build()
_orig_bf = expr.build_functions


def _align(col: str, df: pd.DataFrame) -> pd.Series:
    # daily bars are stamped at their 00:00 UTC open = the table's date (the value known at that bar's close)
    return TAB[col].reindex(df.index)


def _bf(df: pd.DataFrame):
    f = _orig_bf(df)
    f["cbreadth"] = lambda n=50: _align(f"brd{int(n)}", df)
    f["altbtc"] = lambda: _align("altbtc", df)
    f["stable"] = lambda: _align("stable", df)
    return f


expr.build_functions = _bf
