"""Candlestick, trend-line and harmonic detectors against hand-built bars and the modules' own worked examples.
Causality (no lookahead) is covered for every DSL name in tests/test_strategy_engine.py."""

import numpy as np
import pandas as pd
import pytest

from edgewise.strategies.expr import Evaluator
from edgewise.ta import candles, harmonic, library, lines

# 20 small falling candles: close 200, 198, ... 162. Each (open, high, low, close).
DOWN = [(201 - 2 * i, 202 - 2 * i, 199 - 2 * i, 200 - 2 * i) for i in range(20)]

BULLISH = {  # pattern -> the bars that follow the falling run
    "hammer": [(160, 162, 154, 162)],
    "inverted_hammer": [(160, 165, 160, 161)],
    "marubozu_bull": [(160, 170, 160, 170)],
    "dragonfly_doji": [(160, 160, 150, 160)],
    "engulfing_bull": [(162, 163, 159, 160), (159, 165, 158, 164)],
    "piercing": [(162, 163, 151, 152), (150, 159, 149, 158)],
    "tweezer_bottom": [(162, 163, 155, 158), (158, 162, 155, 161)],
    "morning_star": [(162, 163, 149, 150), (147, 149, 146, 148), (149, 159, 148, 158)],
    "three_white_soldiers": [(150, 156, 149.5, 155), (153, 160, 152.5, 159), (157, 164, 156.5, 163)],
}
MIRROR = {"hammer": "shooting_star", "inverted_hammer": "hanging_man", "marubozu_bull": "marubozu_bear",
          "dragonfly_doji": "gravestone_doji", "engulfing_bull": "engulfing_bear", "piercing": "dark_cloud",
          "tweezer_bottom": "tweezer_top", "morning_star": "evening_star",
          "three_white_soldiers": "three_black_crows"}


def frame(bars, flip=False):
    """Bars to a frame. flip=True turns the picture upside down (price -> 400 - price), so a falling run becomes a
    rising one and every bullish shape becomes its bearish twin."""
    a = np.array(bars, dtype=float)
    if flip:
        a = 400 - a[:, [0, 2, 1, 3]]
    idx = pd.date_range("2026-01-01", periods=len(a), freq="1D", tz="UTC")
    return pd.DataFrame({"open": a[:, 0], "high": a[:, 1], "low": a[:, 2], "close": a[:, 3], "volume": 1000.0}, index=idx)


@pytest.mark.parametrize("name", list(BULLISH))
def test_each_pattern_fires_on_its_last_bar_and_its_mirror_fires_upside_down(name):
    df = frame(DOWN + BULLISH[name])
    hit = candles.candle(df, name)
    assert hit.iloc[-1] and not hit.iloc[:20].any()
    twin = candles.candle(frame(DOWN + BULLISH[name], flip=True), MIRROR[name])
    assert twin.iloc[-1] and not twin.iloc[:20].any()
    assert candles.BIAS[name] == 1 and candles.BIAS[MIRROR[name]] == -1


def test_context_decides_the_name():
    """The module: a hammer shape in an uptrend is not a hammer, it is a hanging man."""
    up = frame(DOWN, flip=True)
    shape = pd.DataFrame({"open": [240.0], "high": [242.0], "low": [234.0], "close": [242.0], "volume": [1000.0]},
                         index=[up.index[-1] + pd.Timedelta(days=1)])
    df = pd.concat([up, shape])
    assert not candles.candle(df, "hammer").iloc[-1]
    assert candles.candle(df, "hanging_man").iloc[-1]
    assert candles.candle(df, "hammer", trend=0).iloc[-1]  # with the trend test off the shape alone counts


def test_doji_and_spinning_top_do_not_overlap():
    df = frame(DOWN + [(160, 163, 157, 160), (159, 165, 155, 161)])
    assert candles.candle(df, "doji").iloc[-2] and not candles.candle(df, "spinning_top").iloc[-2]
    assert candles.candle(df, "spinning_top").iloc[-1] and not candles.candle(df, "doji").iloc[-1]
    with pytest.raises(ValueError):
        candles.candle(df, "not_a_pattern")


def test_module_worked_examples():
    """Part III: O=100 H=120 L=95 C=115 gives range 25, body 15, body 60%, shadows 5 and 5, shadow ratio 1.
    Part I: H=150 L=100 C=120 gives P 123.33, R1 146.67, S1 96.67, R2 173.33, S2 73.33."""
    df = frame([(100, 120, 95, 115)])
    p = candles.parts(df)
    assert (p["rng"].iloc[0], p["body"].iloc[0], p["us"].iloc[0], p["ls"].iloc[0]) == (25, 15, 5, 5)
    assert candles.body_pct(df).iloc[0] == 60 and candles.shadow_ratio(df).iloc[0] == 1
    two = frame([(110, 150, 100, 120), (120, 125, 118, 122)])  # day 2 reads day 1's pivots
    piv = library.pivots_classic(two, "D")
    got = [round(float(piv[k].iloc[1]), 2) for k in ("p", "r1", "s1", "r2", "s2")]
    assert got == [123.33, 146.67, 96.67, 173.33, 73.33]
    assert Evaluator(frame(DOWN + BULLISH["hammer"])).eval("candle('hammer') and body_pct() < 30").iloc[-1]


def test_trendline_joins_the_last_two_confirmed_swing_lows():
    """Part I's own line: support = 2x + 100. Swing lows at bar 5 (110) and bar 15 (130) put the line at 2x + 100;
    it is unknown until the second low is confirmed, 3 bars later."""
    low = np.array([300 + 5 * min(abs(i - 5), abs(i - 15)) for i in range(30)], float)  # two dips, then a rise
    low[5], low[15] = 110, 130
    idx = pd.date_range("2026-01-01", periods=30, freq="1D", tz="UTC")
    df = pd.DataFrame({"open": low + 2, "high": low + 4, "low": low, "close": low + 2, "volume": 1.0}, index=idx)
    line = lines.trendline(df, "up", 3)
    assert line.iloc[:18].isna().all()
    assert line.iloc[18] == pytest.approx(2 * 18 + 100) and line.iloc[24] == pytest.approx(2 * 24 + 100)
    with pytest.raises(ValueError):
        lines.trendline(df, "sideways")


def test_harmonic_names_and_projected_levels():
    """Ideal ratios name the pattern; the projected D for a bullish Gartley on X=100, A=200 is 121.4 (0.786 of XA)."""
    assert harmonic.classify([100, 200, 138.2, 180, 121.4])["name"] == "Gartley"
    assert harmonic.classify([100, 200, 155, 185, 111.4])["name"] == "Bat"
    assert harmonic.classify([100, 200, 121.4, 170, 73])["name"] == "Butterfly"
    assert harmonic.classify([100, 200, 138.2, 180, 38.2])["name"] == "Crab"
    assert harmonic.classify([100, 200, 111.4, 160, 38.2])["name"] == "Deep Crab"
    assert harmonic.classify([100, 200, 165, 195, 87])["name"] == "Alternate Bat"
    assert harmonic.classify([100, 200, 150, 230, 127.8])["name"] == "Cypher"  # C beyond A, D = 0.786 of XC
    assert harmonic.classify([100, 200, 190, 195, 150])["name"] is None
    proj = {p["name"]: p for p in harmonic.project(100, 200, 138.2, 180)}
    # the same four swings also allow a Crab further down: a pattern has its name only once the fifth swing is in
    assert set(proj) == {"Gartley", "Crab"} and proj["Gartley"]["d"] == pytest.approx(121.4)
    assert proj["Crab"]["d"] == pytest.approx(38.2) and proj["Gartley"]["side"] == 1
    bear = {p["name"]: p for p in harmonic.project(200, 100, 161.8, 120)}  # the same picture upside down
    assert bear["Gartley"]["d"] == pytest.approx(178.6) and bear["Gartley"]["side"] == -1
