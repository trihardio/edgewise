"""Foreign net buying for the DSL (edgewise.data.foreign): values, alignment and no lookahead."""

import numpy as np
import pandas as pd

from edgewise.data import foreign as fo


def source(n=60):
    days = pd.bdate_range("2024-01-01", periods=n)
    rng = np.random.default_rng(7)
    net = pd.DataFrame({"AAAA": rng.normal(0, 5e9, n), "BBBB": np.full(n, 2e9)}, index=days)
    val = pd.DataFrame({"AAAA": np.full(n, 40e9), "BBBB": np.full(n, 20e9)}, index=days)
    return {"net": net, "value": val}


def daily(symbol, days):
    idx = pd.DatetimeIndex(days).tz_localize("Asia/Jakarta").tz_convert("UTC")  # a Jakarta session is the day before in UTC
    df = pd.DataFrame({c: 100.0 for c in ("open", "high", "low", "close")}, index=idx)
    df["volume"] = 1.0
    df.attrs["symbol"] = symbol
    return df


def test_share_and_days_on_daily_bars():
    src = source()
    df = daily("IDX:BBBB", src["net"].index)
    share = fo.for_bars(df, "share", 20, src)
    days = fo.for_bars(df, "days", 20, src)
    assert share.iloc[:19].isna().all() and abs(share.iloc[19] - 0.10) < 1e-12  # 2bn net on 20bn traded
    assert days.iloc[19] == 20 and days.iloc[-1] == 20


def test_no_lookahead_on_daily_bars():
    src = source()
    df = daily("IDX:AAAA", src["net"].index)
    full = fo.for_bars(df, "share", 20, src)
    cut = {k: v.iloc[:40] for k, v in src.items()}  # the table ends 20 sessions earlier
    part = fo.for_bars(df, "share", 20, cut)
    pd.testing.assert_series_equal(full.iloc[:40], part.iloc[:40])  # later sessions never change earlier readings
    assert part.iloc[40:].isna().all()  # no table row: NaN, so a rule is false


def test_intraday_bars_read_the_session_before():
    src = source()
    day = src["net"].index[30]
    idx = pd.date_range(day + pd.Timedelta(hours=9), periods=6, freq="1h", tz="Asia/Jakarta").tz_convert("UTC")
    df = pd.DataFrame({c: 100.0 for c in ("open", "high", "low", "close", "volume")}, index=idx)
    df.attrs["symbol"] = "IDX:AAAA"
    got = fo.for_bars(df, "share", 20, src)
    want = fo.series("AAAA", "share", 20, src).loc[src["net"].index[29]]
    assert np.allclose(got.to_numpy(), want)


def test_unknown_stock_other_market_and_unnamed_bars_read_nan():
    src = source()
    days = src["net"].index
    assert fo.for_bars(daily("IDX:ZZZZ", days), "share", 20, src).isna().all()
    assert fo.for_bars(daily("NASDAQ:AAPL", days), "share", 20, src).isna().all()
    unnamed = daily("IDX:AAAA", days)
    unnamed.attrs.clear()
    assert fo.for_bars(unnamed, "days", 20, src).isna().all()
