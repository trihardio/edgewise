"""Market breadth (data/breadth.py): the table's arithmetic and, above all, its timing (no lookahead)."""

import numpy as np
import pandas as pd
import pytest

from edgewise.data import breadth
from edgewise.strategies.expr import Evaluator


def _table(days: pd.DatetimeIndex) -> pd.DataFrame:
    v = np.arange(len(days), dtype=float) / 100  # 0.00, 0.01, ...: each session has its own value
    return pd.DataFrame({"n": 500, "above20": v, "above50": v, "above200": v}, index=days)


def _bars(index: pd.DatetimeIndex) -> pd.DataFrame:
    return pd.DataFrame({"open": 100.0, "high": 101.0, "low": 99.0, "close": 100.0, "volume": 1000.0}, index=index)


def test_compute_counts_stocks_above_their_average(monkeypatch):
    monkeypatch.setattr(breadth, "MIN_STOCKS", 2)
    monkeypatch.setattr(breadth, "WINDOWS", (2,))
    days = pd.date_range("2025-01-01", periods=4, freq="D")
    closes = {"A": pd.Series([1.0, 2, 3, 4], index=days), "B": pd.Series([4.0, 3, 2, 1], index=days),
              "C": pd.Series([1.0, 1, 2, 2], index=days)}
    out = breadth.compute(closes)
    assert np.isnan(out["above2"].iloc[0])           # no 2-day average on the first day
    assert out["above2"].iloc[1] == pytest.approx(1 / 3, abs=1e-4)   # A above; B below; C equal is not above
    assert out["above2"].iloc[2] == pytest.approx(2 / 3, abs=1e-4)   # A and C above


def test_daily_bar_reads_its_own_session_and_nothing_later():
    days = pd.date_range("2025-03-03", periods=10, freq="B")
    t = _table(days)
    df = _bars(pd.DatetimeIndex(days).tz_localize("UTC"))  # daily bars are stamped 00:00 UTC on the session date
    out = breadth.for_bars(df, 50, source=t)
    assert list(out.round(2)) == [round(i / 100, 2) for i in range(10)]
    cut = breadth.for_bars(df.iloc[:6], 50, source=t.iloc[:6])  # the same bars with the future removed
    assert list(cut) == list(out.iloc[:6])
    later = _bars(pd.DatetimeIndex([days[-1] + pd.Timedelta(days=3)]).tz_localize("UTC"))
    assert np.isnan(breadth.for_bars(later, 50, source=t).iloc[0])  # a session the table does not have: no value


def test_bars_without_a_timezone_read_the_same_sessions():
    # the Brief's panel and the Screener's Yahoo bars carry plain session dates; they used to raise, and the Brief
    # counted the error as "cannot run on this stock", so breadth-gated daily strategies never gave a pick
    days = pd.date_range("2025-03-03", periods=10, freq="B")
    t = _table(days)
    aware = breadth.for_bars(_bars(pd.DatetimeIndex(days).tz_localize("UTC")), 50, source=t)
    naive = breadth.for_bars(_bars(pd.DatetimeIndex(days)), 50, source=t)
    assert list(naive) == list(aware)


def test_intraday_bar_reads_the_session_before_its_own():
    days = pd.date_range("2025-03-03", periods=5, freq="B")  # Mon..Fri
    t = _table(days)
    stamps = [pd.Timestamp(f"{d.date()} {h}:00", tz="Asia/Jakarta") for d in days for h in (9, 10, 15)]
    df = _bars(pd.DatetimeIndex(stamps).tz_convert("UTC"))
    out = breadth.for_bars(df, 50, source=t)
    assert out.iloc[:3].isna().all()                     # Monday: no earlier session in the table
    assert list(out.iloc[3:6]) == [0.0, 0.0, 0.0]         # Tuesday reads Monday, never Tuesday's own close
    assert list(out.iloc[12:15]) == [0.03, 0.03, 0.03]    # Friday reads Thursday
    monday = _bars(pd.DatetimeIndex([pd.Timestamp("2025-03-10 10:00", tz="Asia/Jakarta")]).tz_convert("UTC").append(
        pd.DatetimeIndex([pd.Timestamp("2025-03-10 11:00", tz="Asia/Jakarta")]).tz_convert("UTC")))
    assert list(breadth.for_bars(monday, 50, source=t)) == [0.04, 0.04]   # the next session reads the table's last row
    stale = _bars(pd.DatetimeIndex([pd.Timestamp("2025-03-20 10:00", tz="Asia/Jakarta"),
                                    pd.Timestamp("2025-03-20 11:00", tz="Asia/Jakarta")]).tz_convert("UTC"))
    assert breadth.for_bars(stale, 50, source=t).isna().all()             # a table two weeks old blocks, it does not guess


def test_dsl_function_reads_the_table_and_missing_table_is_nan(tmp_path, monkeypatch):
    days = pd.date_range("2025-03-03", periods=6, freq="B")
    monkeypatch.setattr(breadth, "CACHE", tmp_path)
    df = _bars(pd.DatetimeIndex(days).tz_localize("UTC"))
    assert Evaluator(df).eval("breadth(50)").isna().all()                 # no table yet
    _table(days).rename_axis("date").to_csv(breadth.file("idx"))
    assert list(Evaluator(df).eval_bool("breadth(50) > 0.02")) == [False, False, False, True, True, True]
    with pytest.raises(Exception, match="20, 50, 200"):
        Evaluator(df).eval("breadth(30)")


def test_used_by_finds_the_call_anywhere_in_a_spec():
    assert breadth.used_by({"long": {"rules": ["close > 1", "breadth(50) > 0.5"]}})
    assert breadth.used_by({"indicators": {"wide": "breadth(200)"}})
    assert not breadth.used_by({"long": {"rules": ["close > sma(close, 50)"]}})
