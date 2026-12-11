"""Value area (vah/val), breaker blocks, rolling Hurst and half-life: known answers, and the same numbers as the
Quant tab's own functions. Their no-lookahead check is in test_strategy_engine.py (CALLS)."""
import numpy as np
import pandas as pd
import pytest

from edgewise.data.market import synthetic
from edgewise.quant import diagnostics as dg
from edgewise.strategies.expr import Evaluator
from edgewise.ta import library as lib
from edgewise.ta import zones as zn


# ── value area ───────────────────────────────────────────────────────────────────────────────────────────────────
def test_value_area_adds_the_heavier_neighbour_bin_until_it_holds_70_percent():
    hist = np.array([1, 2, 10, 20, 10, 3, 1, 0, 0, 0], float)  # total 47: 70% = 32.9
    edges = np.arange(11, dtype=float)
    # POC bin 3 (20). Neighbours 10 and 10 tie: up (20 + 10 = 30). Then 3 above, 10 below: below (40 >= 32.9).
    assert lib._value_area(hist, edges, 70) == (2.0, 5.0)
    assert lib._value_area(hist, edges, 100) == (0.0, 7.0)  # the empty bins above bin 6 are never added


def test_value_area_edges_when_the_poc_sits_at_the_edge_of_the_range():
    hist = np.array([50, 10, 5, 0], float)
    edges = np.arange(5, dtype=float)
    assert lib._value_area(hist, edges, 70) == (0.0, 1.0)  # the POC bin alone is 77%
    assert lib._value_area(np.array([5, 10, 50], float), edges[:4], 90) == (1.0, 3.0)  # only one side left: take it


@pytest.fixture(scope="module")
def bars():
    return synthetic("tests", "1h", n=600)


def test_val_poc_vah_are_ordered_and_hold_the_asked_share_of_volume(bars):
    n, bins = 100, 30
    v, h, p = lib.val(bars, n, bins, 70), lib.vah(bars, n, bins, 70), lib.poc(bars, n, bins)
    assert v.iloc[: n - 1].isna().all() and h.iloc[: n - 1].isna().all()
    ok = v.notna()
    assert ok.sum() == len(bars) - n + 1 and (v[ok] <= p[ok]).all() and (p[ok] <= h[ok]).all()
    i = len(bars) - 1  # the last window, by hand
    tp = ((bars["high"] + bars["low"] + bars["close"]) / 3).to_numpy()[i - n + 1:i + 1]
    inside = bars["volume"].to_numpy()[i - n + 1:i + 1][(tp >= v.iloc[i]) & (tp <= h.iloc[i])].sum()
    assert inside >= 0.7 * bars["volume"].iloc[i - n + 1:i + 1].sum()


def test_a_wider_share_never_narrows_the_value_area(bars):
    v70, h70 = lib.val(bars, 100, 30, 70), lib.vah(bars, 100, 30, 70)
    v90, h90 = lib.val(bars, 100, 30, 90), lib.vah(bars, 100, 30, 90)
    assert (v90.dropna() <= v70.dropna()).all() and (h90.dropna() >= h70.dropna()).all()


def test_no_volume_gives_no_value_area(bars):
    dead = bars.assign(volume=0.0)
    assert lib.vah(dead, 50).isna().all() and lib.val(dead, 50).isna().all()


# ── breaker blocks ───────────────────────────────────────────────────────────────────────────────────────────────
def _bars(rows):
    """rows of (open, high, low, close)."""
    idx = pd.date_range("2024-01-01", periods=len(rows), freq="1h", tz="UTC")
    return pd.DataFrame(rows, columns=["open", "high", "low", "close"], index=idx).assign(volume=1000.0)


def _flags(n, *at):
    return pd.Series([i in at for i in range(n)])


def test_bull_breaker_is_a_bearish_order_block_that_price_closed_above_then_retests_from_above(monkeypatch):
    rows = [(100, 101, 99, 100)] * 3 + [
        (100, 104, 99, 103),   # 3: the last up candle before the break down: bearish OB, zone 99..104
        (103, 103, 95, 96),    # 4: the break of structure down (patched in)
        (96, 101, 95, 100),    # 5: still under the zone's top
        (100, 106, 99, 105),   # 6: closes above 104: the OB failed, the zone flips to support
        (105, 108, 105, 107),  # 7: no touch of the zone
        (107, 108, 103, 106),  # 8: back down into the zone (low 103 <= 104), closes above 99: retest
        (106, 106, 97, 98),    # 9: closes below the zone's bottom: the breaker is dead
        (98, 105, 98, 104),    # 10: touches the old zone again: no flag
    ]
    df = _bars(rows)
    monkeypatch.setattr(zn, "bos_down", lambda d, n=3: _flags(len(d), 4).set_axis(d.index))
    monkeypatch.setattr(zn, "bos_up", lambda d, n=3: _flags(len(d), 99).set_axis(d.index))
    got = zn.breaker_bull(df, 3, 10, 50)
    assert got.tolist() == [i == 8 for i in range(len(rows))]
    assert not zn.breaker_bear(df, 3, 10, 50).any()


def test_bear_breaker_is_the_mirror(monkeypatch):
    rows = [(100, 101, 99, 100)] * 3 + [
        (100, 101, 96, 97),    # 3: the last down candle before the break up: bullish OB, zone 96..101
        (97, 105, 97, 104),    # 4: the break of structure up (patched in)
        (104, 105, 100, 102),  # 5: still above the zone's bottom
        (102, 103, 94, 95),    # 6: closes below 96: the OB failed, the zone flips to resistance
        (95, 95, 92, 93),      # 7: no touch of the zone
        (93, 98, 92, 94),      # 8: back up into the zone (high 98 >= 96), closes below 101: retest
        (94, 103, 94, 102),    # 9: closes above the zone's top: dead
    ]
    df = _bars(rows)
    monkeypatch.setattr(zn, "bos_up", lambda d, n=3: _flags(len(d), 4).set_axis(d.index))
    monkeypatch.setattr(zn, "bos_down", lambda d, n=3: _flags(len(d), 99).set_axis(d.index))
    assert zn.breaker_bear(df, 3, 10, 50).tolist() == [i == 8 for i in range(len(rows))]
    assert not zn.breaker_bull(df, 3, 10, 50).any()


def test_a_block_older_than_max_age_does_not_flip(monkeypatch):
    rows = [(100, 101, 99, 100)] * 3 + [(100, 104, 99, 103), (103, 103, 95, 96)] + [(96, 98, 95, 97)] * 6 + [
        (97, 106, 96, 105), (105, 106, 103, 105)]
    df = _bars(rows)
    monkeypatch.setattr(zn, "bos_down", lambda d, n=3: _flags(len(d), 4).set_axis(d.index))
    monkeypatch.setattr(zn, "bos_up", lambda d, n=3: _flags(len(d), 99).set_axis(d.index))
    assert zn.breaker_bull(df, 3, 10, 50).any()  # the close above comes 7 bars after the block: inside max_age 50
    assert not zn.breaker_bull(df, 3, 10, 3).any()  # but not inside 3


# ── Hurst and half-life ──────────────────────────────────────────────────────────────────────────────────────────
def _walk(kind, n=1500, seed=3):
    r = np.random.default_rng(seed)
    e = r.normal(0, 0.01, n)
    if kind == "trend":  # persistent steps
        inc = np.zeros(n)
        for i in range(1, n):
            inc[i] = 0.7 * inc[i - 1] + e[i]
        return pd.Series(100 * np.exp(np.cumsum(inc)))
    if kind == "revert":  # a level pulled back to 100
        x = np.zeros(n)
        for i in range(1, n):
            x[i] = 0.8 * x[i - 1] + e[i]
        return pd.Series(100 * np.exp(x))
    return pd.Series(100 * np.exp(np.cumsum(e)))


def test_hurst_reads_trend_walk_and_reversion_and_matches_the_quant_tab():
    h = {k: lib.hurst(_walk(k), 250) for k in ("trend", "walk", "revert")}
    last = {k: v.iloc[-1] for k, v in h.items()}
    assert last["trend"] > 0.6 and last["revert"] < 0.4 and 0.4 < last["walk"] < 0.6, last
    x = _walk("walk")
    got = lib.hurst(x, 250).iloc[-1]
    assert got == pytest.approx(dg.hurst(np.log(x.iloc[-250:]), 100), abs=1e-6)  # same estimate as quant.diagnostics


def test_hurst_is_nan_until_a_window_and_for_a_non_positive_price():
    x = _walk("walk", 400)
    h = lib.hurst(x, 250)
    assert h.iloc[:249].isna().all() and h.iloc[249:].notna().all()
    bad = x.copy()
    bad.iloc[-10] = -5.0  # a price at or below zero has no log: every window holding it is NaN
    assert np.isnan(lib.hurst(bad, 250).iloc[-1]) and lib.hurst(bad, 250).iloc[389] == lib.hurst(x, 250).iloc[389] > 0


def test_half_life_matches_the_quant_tab_and_the_ar1_truth():
    r = np.random.default_rng(5)
    x = np.zeros(2000)
    for i in range(1, 2000):
        x[i] = 0.9 * x[i - 1] + r.normal()
    s = pd.Series(x)
    hl = lib.half_life(s, 500)
    assert hl.iloc[-1] == pytest.approx(dg.half_life(x[-500:]), abs=1e-6)
    assert hl.iloc[-1] == pytest.approx(np.log(0.5) / np.log(0.9), abs=2.0)  # 6.6 bars
    assert lib.half_life(pd.Series(np.cumsum(r.normal(size=600))), 250).dropna().le(125).all()  # never past half a window


def test_the_dsl_names_reach_the_functions():
    df = synthetic("tests", "1h", n=400)
    ev = Evaluator(df)
    assert ev.eval("vah(100)").equals(lib.vah(df, 100))
    assert ev.eval("val(100, 30, 80)").equals(lib.val(df, 100, 30, 80))
    assert ev.eval("breaker_bull(3)").equals(zn.breaker_bull(df, 3))
    assert ev.eval("hurst(close, 250)").equals(lib.hurst(df["close"], 250))
    assert ev.eval("half_life(close, 100)").equals(lib.half_life(df["close"], 100))


@pytest.mark.parametrize("expr", ["breaker_bull(3)", "breaker_bear(3)", "vah(60,20)", "val(60,20,80)",
                                  "hurst(close,120)", "half_life(close - sma(close, 50), 100)"])
def test_no_bar_changes_when_later_bars_arrive(bars, expr):
    """The causality test in test_strategy_engine.py checks three bars; this one checks every 11th."""
    full = Evaluator(bars).eval(expr)
    for k in range(130, len(bars), 11):
        a, b = full.iloc[k], Evaluator(bars.iloc[: k + 1]).eval(expr).iloc[k]
        assert (pd.isna(a) and pd.isna(b)) or a == pytest.approx(b, rel=1e-6, abs=1e-9), f"{expr} at bar {k}"
