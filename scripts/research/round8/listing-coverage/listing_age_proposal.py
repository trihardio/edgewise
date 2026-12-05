"""PROPOSAL ONLY (not wired in; src/ is untouched): how the live scan's `listing_age()` in
src/edgewise/strategies/expr.py would read the listing date per venue if the main session adopts a group after its look.
No AI; per coin at most one cheap request a day, and none once the date is known (a first listing day never changes).

  BINANCE:<X>USDT[.P]  listing day = min(first Binance spot daily bar of the coin, the perp's listing day).
      spot:  api/v3/klines?symbol=<COIN>USDT&interval=1d&startTime=0&limit=1   (what _spot_start reads today)
      perp:  fapi/v1/exchangeInfo onboardDate (ONE request a day for all perps). Measured on 268 perps listed before
             2024-07-01: equal to the first traded candle's day for 175, within 2 days for 246; 9 were later by 80-1769
             days (contract relaunches: BNX, CTK, CVC, CVX, ICP, LIT, MAVIA, SLP, TLM). The min() with spot fixes those
             that have a spot pair; for a perp with no spot pair whose onboardDate age is 0-30 days, confirm once with
             fapi/v1/klines?symbol=<X>USDT&interval=1d&startTime=0&limit=1 (weight 1). Whether that call returns
             pre-relaunch bars is unverified.
      Effect: spot-first coins unchanged; perp-first coins get an age from the perp (today NaN); coins whose spot came
      months after the perp (BLUR, PYTH, WIF, 1000BONK) stop being aged from the late spot listing.
  BYBIT:<X>USDT.P  listing day = launchTime from v5/market/instruments-info?category=linear (one paginated read a day
      for all symbols), used ONLY when the coin's Binance listing day (above) is missing or no more than 3 days before
      launchTime; otherwise NaN (Bybit listings of coins already on Binance = the placebo group, no edge on design).
      Measured on 398 Bybit perps listed before 2024-07-01: launchTime day = first traded daily kline day for 340, within
      1 day for 381, 7-62 days earlier than the first trade for 12. Four old perps carry launchTime 2018-01-01 (BCH, LINK,
      LTC, XTZ): harmless, they are old coins.
  Coin names: strip a leading 10..0 or 1M multiplier and a trailing 1000/10000 (1000PEPE, SHIB1000, 10000000AIDOGE),
  plus aliases measured by twin_check.py (LUNA2 -> LUNA, DODOX -> DODO). Today's _spot_start strips only 1000000/1000/1M.
  A halt or relaunch never restarts the count (first listing only), as the live code already does since D-152.
"""
from __future__ import annotations

import re

import numpy as np
import pandas as pd

_MULT = re.compile(r"^(10+|1M)(?=[A-Z])")
_TAIL = re.compile(r"(?<=[A-Z])(1000|10000)$")
ALIAS = {"LUNA2": "LUNA", "DODOX": "DODO"}
NEAR = pd.Timedelta("3D")


def coin(symbol: str) -> str:
    """'BYBIT:1000PEPEUSDT.P' -> 'PEPE'."""
    base = symbol.partition(":")[2].removesuffix(".P").removesuffix("USDT")
    return ALIAS.get(base, _TAIL.sub("", _MULT.sub("", base)))


def listing_day(symbol: str, binance_spot: pd.Timestamp | None, binance_perp: pd.Timestamp | None,
                bybit_launch: pd.Timestamp | None) -> pd.Timestamp | None:
    """The day listing_age() counts from. Inputs are the persisted first-listing days of the symbol's coin."""
    first_bin = min((t for t in (binance_spot, binance_perp) if t is not None), default=None)
    if symbol.startswith("BINANCE:"):
        return first_bin
    if symbol.startswith("BYBIT:") and bybit_launch is not None:
        if first_bin is None or first_bin >= bybit_launch.floor("D") - NEAR:
            return bybit_launch.floor("D")
    return None


def listing_age(index: pd.DatetimeIndex, day: pd.Timestamp | None) -> pd.Series:
    """Whole days from the listing day to each bar's day (0 on it), NaN before it or with no listing day."""
    if day is None:
        return pd.Series(np.nan, index=index)
    age = (index.normalize() - day.normalize()).days.astype(float)
    return pd.Series(np.where(age >= 0, age, np.nan), index=index)


T = pd.Timestamp
assert coin("BYBIT:1000PEPEUSDT.P") == "PEPE" and coin("BYBIT:SHIB1000USDT.P") == "SHIB" and coin("BINANCE:1INCHUSDT") == "1INCH"
assert listing_day("BYBIT:XUSDT.P", None, None, T("2024-03-01", tz="UTC")) == T("2024-03-01", tz="UTC")
assert listing_day("BYBIT:XUSDT.P", T("2021-01-01", tz="UTC"), None, T("2024-03-01", tz="UTC")) is None
assert listing_day("BYBIT:XUSDT.P", None, T("2024-02-28", tz="UTC"), T("2024-03-01", tz="UTC")) == T("2024-03-01", tz="UTC")
assert listing_day("BINANCE:XUSDT.P", T("2024-05-01", tz="UTC"), T("2024-02-01", tz="UTC"), None) == T("2024-02-01", tz="UTC")
