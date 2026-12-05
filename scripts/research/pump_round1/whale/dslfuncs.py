"""Research copies of the new DSL inputs this search may need (the main session adds the real ones to src/ with a
causality test). Each is a level reading at the bar's close from Binance's USDT-M futures metrics (5-min rows):

  whale_ratio()   top traders' long/short POSITION ratio   archive sum_toptrader_long_short_ratio
                  live GET https://fapi.binance.com/futures/data/topLongShortPositionRatio?symbol=<PERP>&period=5m
  retail_ratio()  all accounts' long/short ratio           archive count_long_short_ratio
                  live GET https://fapi.binance.com/futures/data/globalLongShortAccountRatio?symbol=<PERP>&period=5m
  oi()            open interest in coins                   archive sum_open_interest
                  live GET https://fapi.binance.com/futures/data/openInterestHist?symbol=<PERP>&period=5m (sumOpenInterest)

Timing rule: the reading for a bar that closes at C is the last row stamped T <= C - 5 min (a row is used only from
5 minutes after its stamp, whichever 5 minutes it describes); NaN when no row lies in [C - 35 min, C - 5 min] or the
value is <= 0. Changes are written with prev(): `whale_ratio() / prev(whale_ratio(), 4) - 1` on 1 h bars is the
change over the last 4 hours. Live endpoints keep 30 days of 5-min rows (limit 500 a request).
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402

from edgewise.strategies import expr  # noqa: E402

COL = {"whale_ratio": "sum_toptrader_long_short_ratio", "retail_ratio": "count_long_short_ratio",
       "oi": "sum_open_interest"}
_MEMO: dict[str, pd.DataFrame | None] = {}


def reading(df: pd.DataFrame, name: str) -> pd.Series:
    sym = str(df.attrs.get("symbol") or "").upper().partition(":")[2].removesuffix(".P")
    if sym not in _MEMO:
        m = lib.metrics(sym) if sym else None
        if m is not None:
            m = m.copy()
            for c in COL.values():
                m.loc[m[c] <= 0, c] = np.nan
        _MEMO[sym] = m
    m = _MEMO[sym]
    if m is None or len(df) < 2:
        return pd.Series(np.nan, index=df.index)
    step = pd.Series(df.index).diff().median()
    close = (df.index + step).as_unit("ns").asi8
    return pd.Series(lib.asof(m, COL[name], close), index=df.index)


_orig = expr.build_functions


def _build(df: pd.DataFrame):
    f = _orig(df)
    for name in COL:
        f[name] = (lambda n: (lambda: reading(df, n)))(name)
    return f


expr.build_functions = _build
