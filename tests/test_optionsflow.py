"""Options-flow signals and parsers (src/edgewise/quant/optionsflow.py). Offline: synthetic series and fixtures."""

from datetime import UTC, datetime

import numpy as np
import pandas as pd

from edgewise.quant import optionsflow as of


def _series(n: int = 700, seed: int = 0) -> pd.Series:
    rng = np.random.default_rng(seed)
    return pd.Series(rng.normal(1, 0.2, n), pd.bdate_range("2015-01-01", periods=n), name="x")


def _same_before(fn, s: pd.Series, cut: int, **kw) -> None:
    """Causality: values up to `cut` must not change when later bars are replaced."""
    base = fn(s, **kw)
    alt = s.copy()
    alt.iloc[cut + 1:] = alt.iloc[cut + 1:] * 5 + 3
    pd.testing.assert_series_equal(fn(alt, **kw).iloc[:cut + 1], base.iloc[:cut + 1])
    pd.testing.assert_series_equal(fn(s.iloc[:cut + 1], **kw), base.iloc[:cut + 1])


def test_trailing_rank_values_and_warmup():
    s = pd.Series(np.arange(10.0))
    r = of.trailing_rank(s, window=5)
    assert r.iloc[:4].isna().all()
    assert r.iloc[4] == (4 + 0.5) / 5  # newest is the max of 5: 4 below, itself counts half
    assert of.trailing_rank(pd.Series([3.0] * 6), window=5).iloc[-1] == 0.5  # all ties
    assert of.trailing_rank(pd.Series([5, 4, 3, 2, 1.0]), window=5).iloc[-1] == 0.1  # the minimum


def test_trailing_rank_skips_gaps_and_is_causal():
    s = _series()
    s.iloc[300:303] = np.nan
    assert of.trailing_rank(s).iloc[300:303].isna().all()
    assert of.trailing_rank(s).iloc[303:].notna().all()  # a short gap does not blank the next 252 days
    _same_before(of.trailing_rank, _series(), 400, window=100)


def test_extremes_labels_and_causality():
    s = _series()
    e = of.extremes(of.trailing_rank(s))
    assert set(e.unique()) == {-1, 0, 1}
    assert abs((e == 1).sum() - 0.1 * s.notna().sum()) < 80
    _same_before(lambda x: of.extremes(of.trailing_rank(x)), s, 500)


def test_term_state_and_back_in_contango():
    r = pd.Series([0.9, 1.1, 1.2, 1.05, 0.95, 0.9, 1.1, 0.95], pd.bdate_range("2020-01-01", periods=8))
    st = of.term_state(r)
    assert st.tolist() == ["contango", "backwardation", "backwardation", "backwardation", "contango", "contango",
                           "backwardation", "contango"]
    flag = of.back_in_contango(r, min_spell=3)
    assert flag.tolist() == [False, False, False, False, True, False, False, False]  # 1-day spell at index 6 ignored
    assert of.back_in_contango(r, min_spell=1).iloc[7]
    _same_before(lambda x: of.back_in_contango(x).astype(float), r, 4)
    _same_before(lambda x: of.term_state(x).map({"contango": 0.0, "flat": 1.0, "backwardation": 2.0}), r, 4)


def test_term_ratio_uses_common_dates_only():
    a = pd.Series([20.0, 21, 22], pd.bdate_range("2020-01-01", periods=3))
    b = pd.Series([25.0, 25], pd.bdate_range("2020-01-02", periods=2))
    assert of.term_ratio(a, b).round(3).tolist() == [0.84, 0.88]


def test_skew_state_is_causal():
    _same_before(lambda x: of.skew_state(x, window=100).astype(float), _series(seed=3), 450)


def test_max_pain():
    k = np.array([90.0, 100.0, 110.0])
    # calls heavy at 90, puts heavy at 110: settling at 100 costs holders least
    assert of.max_pain(k, np.array([100.0, 10, 10]), np.array([10.0, 10, 100])) == 100.0
    assert of.max_pain(k, np.array([0.0, 0, 50]), np.array([0.0, 0, 0])) == 90.0  # only far calls: pin at the bottom


def test_parse_daily_options_fixture():
    def sec(cv, pv, co, po):
        return [{"name": "VOLUME", "call": cv, "put": pv, "total": cv + pv},
                {"name": "OPEN INTEREST", "call": co, "put": po, "total": co + po}]

    obj = {"SUM OF ALL PRODUCTS": sec(100, 120, 1000, 900), "EQUITY OPTIONS": sec(60, 30, 500, 400),
           "INDEX OPTIONS": sec(20, 50, 100, 150)}
    row = of.parse_daily_options(obj)
    df = of.with_ratios(pd.DataFrame([row], index=[pd.Timestamp("2025-01-02")]))
    assert df["total_pc"].iloc[0] == 1.2 and df["equity_pc"].iloc[0] == 0.5 and df["index_pc"].iloc[0] == 2.5
    assert df["equity_oi_pc"].iloc[0] == 0.8


def _smile(k: np.ndarray, f: float, t: float, atm: float, skew: float) -> np.ndarray:
    """IV in % with a linear-in-log-moneyness skew: negative skew means puts richer than calls."""
    return 100 * (atm + skew * np.log(k / f) / (atm * np.sqrt(t)) * 0.1)


def test_rr25_sign_follows_the_smile():
    f, t = 100_000.0, 30 / 365
    k = np.linspace(60_000, 150_000, 40)
    neg = of.rr25(k, _smile(k, f, t, 0.5, -0.5), f, t)
    pos = of.rr25(k, _smile(k, f, t, 0.5, 0.5), f, t)
    flat = of.rr25(k, np.full(len(k), 50.0), f, t)
    assert neg and pos and flat
    assert neg["rr25"] < -1 and pos["rr25"] > 1 and abs(flat["rr25"]) < 1e-9
    assert abs(flat["fly25"]) < 0.5  # a flat smile has no butterfly
    assert of.rr25(k[:5], np.full(5, 50.0), f, t) is None  # too few strikes
    assert of.rr25(k[(k > 98_000) & (k < 102_000)].repeat(3), np.full(3 * len(k[(k > 98_000) & (k < 102_000)]), 50.0), f, t) is None


def test_book_summary_counts_and_skips_junk():
    now = datetime(2026, 11, 25, tzinfo=UTC)
    rows = [{"instrument_name": "BTC-26DEC26-60000-C", "open_interest": 10, "volume": 1, "mark_iv": 50,
             "underlying_price": 60000.0},
            {"instrument_name": "BTC-26DEC26-60000-P", "open_interest": 30, "volume": 3, "mark_iv": 50,
             "underlying_price": 60000.0},
            {"instrument_name": "BTC-PERPETUAL", "open_interest": 999}]
    out = of.book_summary(rows, now)
    assert out["put_call_oi"] == 3.0 and out["put_call_volume_24h"] == 3.0 and out["rr25"] is None
