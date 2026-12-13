"""Macro regime functions: offline on fixtures, causal, and the publication-lag shift."""
import numpy as np
import pandas as pd
import pytest

from edgewise.data.market import DataError
from edgewise.quant import macro


def daily(values, start="2020-01-01"):
    return pd.Series(np.asarray(values, float), index=pd.bdate_range(start, periods=len(values)))


def test_parse_fred_drops_missing_dots():
    s = macro.parse_fred("observation_date,DGS10\n2020-01-01,.\n2020-01-02,1.5\n2020-01-03,1.6\n")
    assert list(s) == [1.5, 1.6] and s.name == "DGS10" and s.index[0] == pd.Timestamp("2020-01-02")


def test_fetch_fred_caches_then_falls_back_to_stale_cache(tmp_path):
    calls = []

    def ok(url):
        calls.append(url)
        return "observation_date,X\n2020-01-02,1\n"

    assert list(macro.fetch_fred("X", cache_dir=tmp_path, getter=ok)) == [1.0]
    macro.fetch_fred("X", cache_dir=tmp_path, getter=ok)
    assert len(calls) == 1  # second call is served from the cache

    def down(url):
        raise OSError("offline")

    old = tmp_path / "fred-X.csv"
    import os
    os.utime(old, (0, 0))  # make the cache stale
    assert list(macro.fetch_fred("X", cache_dir=tmp_path, getter=down)) == [1.0]
    with pytest.raises(DataError):
        macro.fetch_fred("Y", cache_dir=tmp_path, getter=down)


def test_known_on_shifts_by_the_release_lag():
    cpi = pd.Series([100.0, 101.0], index=pd.to_datetime(["2020-01-01", "2020-02-01"]))
    idx = pd.date_range("2020-01-01", "2020-04-01", freq="D")
    k = macro.known_on(cpi, idx, macro.LAG_DAYS["CPIAUCSL"])  # 52 days: 235 of 238 releases since 2007 came by then
    assert pd.isna(k["2020-02-21"])  # January CPI is not counted as public until 2020-02-22
    assert k["2020-02-22"] == 100.0
    assert k["2020-03-23"] == 100.0  # February CPI (dated 02-01) appears on 03-24, not 02-01
    assert k["2020-03-24"] == 101.0


def test_known_on_never_uses_a_later_value_when_history_is_extended():
    s = daily(np.arange(60))
    idx = pd.bdate_range("2020-01-01", periods=80)
    cut = macro.known_on(s.iloc[:40], idx, 1)
    full = macro.known_on(s, idx, 1)
    assert cut.iloc[:41].equals(full.iloc[:41])  # the extra observations only show up after they exist


def test_change_days_is_causal():
    s = daily(np.cumsum(np.random.default_rng(1).normal(size=300)))
    a = macro.change_days(s, 28)
    b = macro.change_days(pd.concat([s.iloc[:200], s.iloc[200:] + 50]), 28)
    pd.testing.assert_series_equal(a.iloc[:200], b.iloc[:200])
    assert a.iloc[-1] == pytest.approx(s.iloc[-1] - s.asof(s.index[-1] - pd.Timedelta(days=28)))


def test_curve_inverted_and_resteepening():
    slope = daily([1.0] * 5 + [-0.5] * 10 + [0.3] * 5 + [0.3] * 300)
    inv, rs = macro.curve_inverted(slope), macro.resteepening(slope, 365)
    assert not inv.iloc[4] and inv.iloc[5] and not inv.iloc[15]
    assert not rs.iloc[:5].any() and not rs.iloc[5:15].any()  # never before or during the inversion
    assert rs.iloc[15] and rs.iloc[100]
    assert not rs.iloc[-1]  # more than a year after the inversion ended: window has rolled past it
    assert not macro.curve_inverted(pd.Series([np.nan, 1.0])).any()


def test_regime_flags_do_not_change_when_later_bars_change():
    rng = np.random.default_rng(3)
    x = daily(np.cumsum(rng.normal(size=500)) + 50)
    y = x.copy()
    y.iloc[300:] += rng.normal(0, 20, 200)
    for fn in (lambda s: macro.above_average(s, 50), lambda s: macro.expanding_top(s.diff(20), 0.8, 60),
               lambda s: macro.resteepening(s - 50, 200), macro.curve_inverted):
        pd.testing.assert_series_equal(fn(x).iloc[:300], fn(y).iloc[:300])


def test_net_liquidity_units_and_rrp_before_start():
    idx = pd.bdate_range("2020-01-01", periods=3)
    walcl, tga = pd.Series(7_000_000.0, idx), pd.Series(900_000.0, idx)  # millions of dollars
    rrp = pd.Series([np.nan, 200.0, 100.0], idx)  # billions of dollars
    out = macro.net_liquidity(walcl, tga, rrp)
    assert list(out) == [6100.0, 5900.0, 6000.0]


def test_snapshot_runs_offline_on_synthetic_series():
    idx = pd.bdate_range(end="2026-11-24", periods=800)
    rng = np.random.default_rng(5)

    def fake(sid):
        base = {"WALCL": 7e6, "WTREGEN": 9e5, "RRPONTSYD": 50.0, "DTWEXBGS": 120.0}.get(sid, 3.0)
        return pd.Series(base + np.cumsum(rng.normal(0, 0.01, 800)) * (base / 3), idx)

    snap = macro.snapshot(idx, fetch=fake)
    assert snap["asof"] == "2026-11-24" and isinstance(snap["inverted_10y3m"], bool)
    assert snap["net_liquidity_bn"] is not None


def test_policy_rate_helpers_units():
    idx = pd.bdate_range("2026-01-01", periods=3)
    up, lo = pd.Series([4.25] * 3, idx), pd.Series([4.0] * 3, idx)
    effr, sofr, bill = pd.Series([4.14] * 3, idx), pd.Series([4.15, 4.30, 4.10], idx), pd.Series([3.9] * 3, idx)
    assert macro.policy_mid(up, lo).iloc[0] == 4.125
    assert macro.funding_gap_bp(sofr, effr).round(6).tolist() == [1.0, 16.0, -4.0]
    assert round(macro.priced_move(bill, effr).iloc[0], 6) == -0.24  # bills below fed funds: cuts priced


def test_board_carries_the_policy_rate_panels():
    idx = pd.bdate_range(end=pd.Timestamp.today().normalize(), periods=2600)
    rng = np.random.default_rng(7)

    def fake(sid):
        base = {"WALCL": 7e6, "WTREGEN": 9e5, "RRPONTSYD": 50.0, "DTWEXBGS": 120.0}.get(sid, 3.0)
        return pd.Series(base + np.cumsum(rng.normal(0, 0.01, len(idx))) * (base / 3), idx)

    keys = [it["key"] for it in macro.board(fetch=fake)["items"]]
    assert {"policy", "effr", "sofr", "funding_gap", "priced_1y"} <= set(keys)
    snap = macro.snapshot(idx, fetch=fake)
    assert snap["effr_pct"] is not None and snap["sofr_minus_effr_bp"] is not None
