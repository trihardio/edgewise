"""Params templating, separate short stops, and the improver's search / Monte Carlo (no vault writes)."""

import math

import numpy as np
import pandas as pd

from edgewise.backtest.improve import _plateau, monte_carlo, search
from edgewise.data.market import synthetic
from edgewise.strategies.spec import build_signals, load_spec

SPEC = """
name: Params Test
market: crypto
symbols: [SYNTH:demo]
timeframe: 1h
params:
  n: {default: 20, grid: [10, 20]}
  rr: {default: 2, grid: [1.5, 2]}
indicators:
  fast: ema(close, {n})
long:
  rules: ["crosses_above(close, fast)"]
short:
  rules: ["crosses_below(close, fast)"]
exit:
  stop: {type: atr, length: 14, mult: 1.5}
  stop_short: {type: percent, value: 1.0}
  target: {type: rr, value: "{rr}"}
risk: {initial_equity: 10000, risk_per_trade_pct: 1.0}
costs: market
"""


def _write(tmp_path):
    p = tmp_path / "params-test.yaml"
    p.write_text(SPEC, encoding="utf-8")
    return p


def test_params_defaults_and_overrides_fill_placeholders(tmp_path):
    p = _write(tmp_path)
    assert load_spec(p).indicators["fast"] == "ema(close, 20)"
    s = load_spec(p, {"n": 10, "rr": 1.5})
    assert s.indicators["fast"] == "ema(close, 10)"
    assert s.exit["target"]["value"] == 1.5 and isinstance(s.exit["target"]["value"], float)


def test_stop_short_is_its_own_distance(tmp_path):
    sig = build_signals(load_spec(_write(tmp_path)), synthetic("t", "1h", n=400))
    expect = sig["close"] * 0.01
    assert np.allclose(sig["stop_dist_short"].dropna(), expect[sig["stop_dist_short"].notna()])
    assert not np.allclose(sig["stop_dist"].dropna().iloc[-50:], sig["stop_dist_short"].iloc[-50:])


def test_search_ranks_every_combo_by_plateau(tmp_path):
    ranked = search(_write(tmp_path), synthetic("t", "1h", n=1500), "SYNTH:demo", max_combos=10, min_trades=1)
    assert len(ranked) == 4
    plateaus = [c["plateau"] for c in ranked]
    assert plateaus == sorted(plateaus, reverse=True)


def test_plateau_averages_neighbours_and_punishes_lone_spikes():
    params = {"a": {"grid": [1, 2, 3]}}
    scored = [{"combo": {"a": 1}, "score": -1.0}, {"combo": {"a": 2}, "score": 5.0}, {"combo": {"a": 3}, "score": -1.0}]
    _plateau(params, scored)
    assert math.isclose(scored[1]["plateau"], 1.0)  # (5 - 1 - 1) / 3


def test_monte_carlo_percentiles_are_ordered():
    r = pd.Series([2.0, -1.0, -1.0, 1.5, -1.0, 3.0, -1.0, -1.0] * 10)
    mc = monte_carlo(r, risk_pct=1.0, runs=500)
    assert 0 <= mc["dd50_pct"] <= mc["dd95_pct"] <= 100
