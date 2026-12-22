"""Shared paths and loaders for lab rescue_crypto."""
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
RES = HERE.parents[1]
ROOT = RES.parents[1]
DATA = HERE / "data"
DATA.mkdir(exist_ok=True)
for p in (ROOT / "src", RES / "round16/p2_data", RES / "round16/p2_crypto", RES / "round17"):
    sys.path.insert(0, str(p))
import panel  # noqa: E402

D17 = RES / "round17/data"
MAJ = {"BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT"}


@lru_cache
def day(k):
    return pd.read_parquet(D17 / f"{k}.parquet")


@lru_cache
def rank_daily():
    """Rank by 30-day median volume, known at the END of the day in the index. NaN under $2M or under 30 days old."""
    q = day("qv")
    med = q.rolling(30, min_periods=15).median()
    age = day("close").notna().cumsum()
    return med.rank(axis=1, ascending=False).where((med >= 2e6) & (age >= 30))


def side_cost(sym):
    return 5e-4 + (2e-4 if sym in MAJ else 1e-3)


def hourly(key):
    ex, s = key.split(":")
    return panel.load(s, "1h", ex)


def funding(key):
    import lib
    f = lib.funding(*key.split(":"))
    if f is None or not len(f):
        return pd.Series(dtype=float)
    f = f if isinstance(f, pd.Series) else f.iloc[:, -1]
    i = pd.DatetimeIndex(f.index)
    i = i.tz_localize("UTC") if i.tz is None else i
    f = pd.Series(f.to_numpy(float), i.round("h").as_unit("ns"))
    return f.groupby(level=0).sum()


def resample(h, tf):
    if tf == "1h":
        return h
    r = h.resample(tf)
    d = pd.DataFrame({"open": r["open"].first(), "high": r["high"].max(), "low": r["low"].min(), "close": r["close"].last(),
                      "volume": r["volume"].sum(), "quote_volume": r["quote_volume"].sum(),
                      "taker": (h["taker"] * h["quote_volume"]).resample(tf).sum() / r["quote_volume"].sum()})
    return d.dropna(subset=["close"])
