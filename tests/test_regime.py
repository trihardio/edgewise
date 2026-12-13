"""regime(): the round 14 market regime (D-188), its timing and its agreement with the research labels."""

import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd

from edgewise.data import regime as rg
from edgewise.strategies.expr import Evaluator

ROOT = Path(__file__).resolve().parents[1]


def _walk(n=400, seed=3):
    days = pd.date_range("2024-01-01", periods=n, freq="D", tz="UTC")
    return pd.Series(100 * np.exp(np.cumsum(np.random.default_rng(seed).normal(0, 0.02, n))), index=days)


def _source(close, market="crypto"):
    lab = rg.label(close)
    lab.index = rg._days(close.index, market)
    return lab


def test_label_reads_trend_and_waits_for_its_sma200():
    up = pd.Series(np.arange(1.0, 301.0))
    assert rg.label(up).iloc[:199].isna().all() and rg.label(up).iloc[-1] == 1
    assert rg.label(up[::-1].reset_index(drop=True)).iloc[-1] == -1


def test_a_daily_bar_never_reads_a_later_session():
    close = _walk()
    df = pd.DataFrame({"close": close})
    before = rg.for_bars(df, "crypto", _source(close))
    later = close.copy()
    later.iloc[300:] *= 0.3  # a crash after session 300 must not change sessions up to 299
    after = rg.for_bars(df, "crypto", _source(later))
    pd.testing.assert_series_equal(before.iloc[:300], after.iloc[:300])
    assert not before.iloc[300:].equals(after.iloc[300:])


def test_an_intraday_bar_reads_the_session_before_its_day():
    close = _walk()
    src = _source(close)
    hours = pd.date_range("2024-12-01", periods=48, freq="1h", tz="UTC")
    got = rg.for_bars(pd.DataFrame({"close": 1.0}, index=hours), "crypto", src)
    assert got.iloc[0] == src[pd.Timestamp("2024-11-30")] and got.iloc[-1] == src[pd.Timestamp("2024-12-01")]


def test_the_dsl_function_and_the_research_labels_agree(monkeypatch):
    close = _walk()
    monkeypatch.setattr(rg, "table", lambda market: _source(close, market))
    bars = pd.DataFrame({"open": close, "high": close, "low": close, "close": close, "volume": 1.0})
    bars.attrs["symbol"] = "BINANCE:BTCUSDT"  # a named frame reads table(), patched above; unnamed reads offline bars
    got = Evaluator(bars).eval('regime("crypto")')
    spec = importlib.util.spec_from_file_location("r14", ROOT / "scripts/research/round14/regimes.py")
    r14 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(r14)
    words = r14.label(close)["regime"].map({"bull": 1.0, "mixed": 0.0, "bear": -1.0, "none": np.nan})
    pd.testing.assert_series_equal(got.rename(None), words.rename(None), check_names=False)


def test_fast_bear_is_a_30_day_fall_of_more_than_15_percent():
    # round 14.5 B (D-190): BTC close below 85% of its close 30 sessions earlier; NaN before 30 sessions exist
    days = pd.date_range("2026-01-01", periods=40, freq="D")
    close = pd.Series([100.0] * 31 + [84.0, 86.0] + [80.0] * 7, index=days)
    fb = rg.fast_bear(close)
    assert fb.iloc[:30].isna().all() and fb.iloc[30] == 0.0
    assert fb.iloc[31] == 1.0 and fb.iloc[32] == 0.0 and (fb.iloc[33:] == 1.0).all()


def test_fast_bear_now_reads_the_last_closed_session_and_never_a_stale_one():
    days = pd.date_range("2026-01-01", periods=40, freq="D")
    close = pd.Series([100.0] * 39 + [80.0], index=days)  # only the last session (2026-02-09) is a fast bear
    at = lambda s: pd.Timestamp(s, tz="UTC")
    assert not rg.fast_bear_now(now=at("2026-02-09 12:00"), close=close)  # 02-09 still forming: reads 02-08
    assert rg.fast_bear_now(now=at("2026-02-10 00:05"), close=close)
    assert not rg.fast_bear_now(now=at("2026-02-20 00:05"), close=close)  # 11 days old: no gate
