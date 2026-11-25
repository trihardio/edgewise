"""Screener `yz_vol`: Yang-Zhang volatility columns (stocks: 20 daily bars; crypto: 24 h of 5-minute candles)."""

import math

import numpy as np
import pandas as pd
import pytest

from edgewise.screener import crypto, stocks
from edgewise.ta import volatility


def ohlc(n: int, seed: int = 7) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    close = 100 * np.exp(np.cumsum(rng.normal(0, 0.01, n)))
    open_ = np.r_[100.0, close[:-1]] * np.exp(rng.normal(0, 0.004, n))  # overnight gaps
    hi = np.maximum(open_, close) * 1.004
    lo = np.minimum(open_, close) * 0.996
    return pd.DataFrame({"open": open_, "high": hi, "low": lo, "close": close, "volume": 1000.0},
                        index=pd.date_range("2025-01-01", periods=n, freq="1D"))


@pytest.mark.parametrize(("market", "per_year"), [("idx", 242), ("us", 252)])
def test_stock_row_yz_vol_matches_the_estimator(market, per_year):
    df = ohlc(60)
    want = volatility.yang_zhang(df, 20, per_year).iloc[-1]
    got = stocks.row(market, "AAA", "", df.rename(columns=str.capitalize))["yz_vol"]  # Yahoo's capitalised columns
    assert math.isfinite(got) and got == pytest.approx(want) and got > 0


def test_stock_row_yz_vol_needs_21_bars():
    assert stocks.row("idx", "AAA", "", ohlc(20))["yz_vol"] is None
    assert stocks.row("idx", "AAA", "", ohlc(21))["yz_vol"] is not None


def candles(n: int) -> list[list[float | None]]:
    df = ohlc(n)
    return [[i * crypto.STEP_MS, o, h, lo, c, 1.0, None]
            for i, (o, h, lo, c) in enumerate(df[["open", "high", "low", "close"]].itertuples(index=False))]


def test_crypto_row_yz_vol_is_24h_of_five_minute_candles():
    bars = candles(crypto.BARS)
    t = {"last": bars[-1][4], "chg_1d": None, "vol_1d": None, "oi": None, "funding_h": None}
    got = crypto.row("XUSDT", t, bars, (None, None))["yz_vol"]
    df = pd.DataFrame([b[1:5] for b in bars], columns=["open", "high", "low", "close"])
    want = volatility.yang_zhang(df, 288, 365 * 288).iloc[-1]
    assert math.isfinite(got) and got == pytest.approx(want) and got > 0
    assert crypto.row("XUSDT", t, bars[1:], (None, None))["yz_vol"] is None  # 288 candles: window not full yet
