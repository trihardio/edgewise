"""Sentiment percentiles and the vol-shock line (src/edgewise/quant/sentiment.py): orientation, causality, lags."""

from dataclasses import replace

import numpy as np
import pandas as pd
import pytest

from edgewise.quant import sentiment as S

IDX = pd.bdate_range("2007-01-01", "2012-12-31")
NOW = pd.Timestamp("2011-06-30")


def walk(seed: int, scale: float = 1.0) -> pd.Series:
    rng = np.random.default_rng(seed)
    return pd.Series(50 + np.cumsum(rng.normal(0, scale, len(IDX))), IDX)


def row(key: str, s: pd.Series) -> S.Row:
    base = next(r for r in S.ROWS if r.key == key)
    return replace(base, load=lambda: s)  # the real orientation, lag and flags, synthetic data


def reading(rows: tuple[S.Row, ...], now: pd.Timestamp) -> dict:
    return {r["key"]: (r["value"], r["pct_now"], r["pct_1m"], r["pct_3m"], r["asof"])
            for r in S.percentiles(now, rows)["rows"]}


def test_orientation_vix_high_is_risk_off_and_leveraged_longs_high_is_risk_on():
    up = pd.Series(np.linspace(10, 40, len(IDX)), IDX)  # ends at its all-time high
    assert next(r for r in S.ROWS if r.key == "vix").sign == -1
    assert next(r for r in S.ROWS if r.key == "cot_spx_lev").sign == +1
    out = {r["key"]: r for r in S.percentiles(IDX[-1], (row("vix", up), row("cot_spx_lev", up.copy())))["rows"]}
    assert out["vix"]["pct_now"] < 1 and out["vix"]["risk_on_when"] == "low"  # VIX at its high: most risk-off
    assert out["cot_spx_lev"]["pct_now"] > 99 and out["cot_spx_lev"]["risk_on_when"] == "high"
    assert out["avg"]["pct_now"] == pytest.approx(50, abs=1)  # one of each cancels in the Average


def test_other_orientations():
    sign = {r.key: r.sign for r in S.ROWS}
    assert [sign[k] for k in ("rv21", "putcall", "baa10y", "hy_oas", "cot_gold", "cot_jpy", "cpi_yoy", "core_accel")] == [-1] * 8
    assert [sign[k] for k in ("be10", "cot_spx_am", "spx_12m", "ihsg_12m")] == [+1] * 4


def test_percentile_needs_a_year_and_24_readings():
    s = walk(1)
    assert S.pct_at(s, +1, pd.Timestamp("2007-06-29")) is None
    assert S.pct_at(s, +1, pd.Timestamp("2008-02-01")) is not None
    assert S.pct_rank(np.array([1.0, 2.0, 3.0, 3.0])) == pytest.approx(75)  # ties count half


def percentile_leaky(known: pd.Series, sign: int, t: pd.Timestamp) -> float:
    """The bug the causality test must catch: today's value ranked against a history that includes the future."""
    h = known.loc[S.START:].to_numpy()
    p = (np.sum(h < known.loc[:t].iloc[-1]) + 0.5 * np.sum(h == known.loc[:t].iloc[-1])) / len(h) * 100
    return p if sign > 0 else 100 - p


def test_causality_deleting_data_after_t_changes_nothing(monkeypatch):
    vix, lev = walk(2, 0.8), walk(3, 0.5)
    full = (row("vix", vix), row("cot_spx_lev", lev))
    cut = (row("vix", vix.loc[:NOW]), row("cot_spx_lev", lev.loc[:NOW]))
    assert reading(full, NOW) == reading(cut, NOW)
    # plant the leak: the same comparison must now fail
    monkeypatch.setattr(S, "pct_at", percentile_leaky)
    assert reading(full, NOW) != reading(cut, NOW)


def test_lagged_series_are_unknown_until_the_lag_has_passed():
    cpi = pd.Series(np.arange(60, dtype=float), pd.date_range("2007-01-01", periods=60, freq="MS"))
    r = row("cpi_yoy", cpi)
    obs = pd.Timestamp("2011-06-01")
    before = S.percentiles(obs + pd.Timedelta(days=S.LAG_INFL - 1), (r,))["rows"][0]
    after = S.percentiles(obs + pd.Timedelta(days=S.LAG_INFL), (r,))["rows"][0]
    assert before["asof"] == "2011-05-01" and after["asof"] == "2011-06-01"


def test_a_dead_source_is_dropped_and_reported_not_fatal():
    def boom() -> pd.Series:
        raise OSError("no network")

    out = S.percentiles(NOW, (replace(row("vix", walk(4)), load=boom), row("spx_12m", walk(5))))
    assert [d["key"] for d in out["dropped"]] == ["vix"] and "no network" in out["dropped"][0]["reason"]
    assert [r["key"] for r in out["rows"]] == ["spx_12m", "avg"]


def test_inflation_transforms():
    s = pd.Series(100 * 1.002 ** np.arange(40), pd.date_range("2007-01-01", periods=40, freq="MS"))
    assert S.yoy(s).iloc[-1] == pytest.approx((1.002**12 - 1) * 100)
    assert abs(S.core_accel(s).iloc[-1]) < 1e-9  # steady 0.2% a month: neither accelerating nor cooling
    hot = s.copy()
    hot.iloc[-3:] = hot.iloc[-4] * 1.01 ** np.arange(1, 4)
    assert S.core_accel(hot).iloc[-1] > 0


def returns(seed: int, spike_at: list[int], n: int = 900) -> pd.Series:
    rng = np.random.default_rng(seed)
    r = rng.normal(0, 0.006, n)
    for i in spike_at:
        r[i : i + 5] = rng.normal(0, 0.05, 5)
    return pd.Series(100 * np.exp(np.cumsum(r)), pd.bdate_range("2015-01-01", periods=n))


def starts_between(close: pd.Series, a: int, b: int) -> int:
    d = pd.DatetimeIndex(S.vol_shock(close)["episodes"])
    return int(((d >= close.index[a]) & (d <= close.index[b])).sum())


def test_vol_shock_marks_one_start_per_episode():
    # seeded noise: plain noise can add its own episodes elsewhere, so only the planted windows are asserted
    close = returns(8, [600, 800])
    assert starts_between(close, 600, 606) == 1 and starts_between(close, 600, 640) == 1  # first spike
    assert starts_between(close, 800, 806) == 1  # a new spike after a quiet spell is a new episode
    assert starts_between(returns(8, [600, 610]), 600, 640) == 1  # a second spike inside the episode is not
    v = S.vol_shock(close)
    assert v["line"] == pytest.approx(v["mean"] + 1.5 * v["sd"])


def test_vol_shock_is_causal_and_a_planted_leak_is_caught(monkeypatch):
    close = returns(8, [600, 800])
    t = close.index[596]  # just before the first spike
    upto = lambda: [d for d in S.vol_shock(close)["episodes"] if pd.Timestamp(d) <= t]
    assert S.vol_shock(close.loc[:t])["episodes"] == upto() != []
    monkeypatch.setattr(S, "rv", lambda c, window=21: S.np.log(c).diff().rolling(window, center=True).std() * 252**0.5 * 100)
    assert S.vol_shock(close.loc[:t])["episodes"] != upto()  # a centred window sees the future: truncating changes the answer


def test_a_month_the_agency_never_published_does_not_stretch_the_year():
    s = pd.Series(100 * 1.002 ** np.arange(40), pd.date_range("2007-01-01", periods=40, freq="MS"))
    gap = s.drop(s.index[30])  # one missing month, as CPI October 2025
    assert S.yoy(gap).iloc[-1] == pytest.approx((1.002**12 - 1) * 100)  # still 12 calendar months, not 13
    assert np.isnan(S.yoy(gap).loc[s.index[30]])
