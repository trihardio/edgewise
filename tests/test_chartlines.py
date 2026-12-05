"""ta/chartlines.py: trend lines by rule (tangent under the swing lows), channel, double top, RSI divergence."""
import numpy as np

from edgewise.ta import chartlines as cl

N = 140
K = np.arange(N)
LINE = 100 + 0.5 * K  # the true support line
LOW = LINE + 8 * np.abs(np.sin(np.pi * K / 40))  # lows rest on it at bars 40, 80 and 120
HIGH, CLOSE = LOW + 4, LOW + 2
PIV = [40, 80, 120]
FRAC = cl.range_frac(HIGH, LOW, CLOSE)


def test_support_line_is_the_tangent_under_the_swing_lows():
    lines = cl.trend_lines(LOW, CLOSE, PIV, FRAC)
    assert len(lines) == 1  # 80 -> 120 alone is two touches only 40 bars apart: not a line yet
    ln = lines[0]
    assert (ln["a"], ln["touches"], ln["cut"], ln["span"]) == (40, PIV, None, 80)
    assert abs(ln["slope"] - 0.5) < 1e-9 and abs(cl.at(ln, N - 1) - LINE[-1]) < 1e-6
    assert cl.choose(lines, N, FRAC, float(CLOSE[-1])) == [ln]


def test_a_close_through_the_line_breaks_it_at_that_bar():
    c = CLOSE.copy()
    c[130] = LINE[130] - 5
    (ln,) = cl.trend_lines(LOW, c, PIV, FRAC)
    assert ln["cut"] == 130 and ln["touches"] == PIV
    assert cl.choose([ln], N, FRAC, float(c[-1])) == [ln]  # broken 9 bars ago: still shown, as broken
    assert cl.choose([{**ln, "cut": N - cl.RECENT - 1}], N, FRAC, float(c[-1])) == []  # an old break is dropped


def test_a_line_that_cuts_through_a_bar_between_its_anchors_is_not_drawn():
    lo = LOW.copy()
    lo[60] = LINE[60] - 10  # not a confirmed swing, but the line 40 -> 80 would run through it
    assert cl.trend_lines(lo, CLOSE, PIV, FRAC) == []


def test_resistance_line_is_the_mirror_on_the_highs_and_far_lines_are_left_out():
    h, c = 400 - LOW, 400 - CLOSE
    (ln,) = cl.trend_lines(h, c, PIV, FRAC, support=False)
    assert abs(ln["slope"] + 0.5) < 1e-9 and ln["touches"] == PIV and ln["cut"] is None
    assert cl.choose([ln], N, FRAC, float(c[-1])) == [ln]
    assert cl.choose([ln], N, FRAC, float(c[-1]) / 3) == []  # price is far below the line now: history, not a level


def test_only_confirmed_swings_anchor_a_line():
    for ln in cl.trend_lines(LOW, CLOSE, PIV[:2], FRAC):  # bar 120 not confirmed yet: it cannot be a touch
        assert set(ln["touches"]) <= set(PIV[:2])


def test_channel_needs_two_swings_on_the_far_side():
    (ln,) = cl.trend_lines(LOW, CLOSE, PIV, FRAC)
    tops = [60, 100]  # the highs peak midway between the lows, 12 above the line
    ch = cl.channel(ln, HIGH, LOW, tops, FRAC)
    assert ch and ch["touches"] == tops and abs(ch["slope"] - ln["slope"]) < 1e-9 and ch["p0"] > ln["p0"]
    assert cl.channel(ln, HIGH, LOW, tops[:1], FRAC) is None


def test_double_top_with_neckline_break_and_target():
    zz = [(0, 100.0, "L"), (20, 150.0, "H"), (35, 130.0, "L"), (50, 149.0, "H")]
    c = np.full(60, 140.0)
    assert cl.double(zz, c, 0.01)["confirmed"] is None
    c[55] = 125.0
    d = cl.double(zz, c, 0.01)
    assert d["kind"] == "double top" and d["confirmed"] == 55 and d["neck"] == (35, 130.0) and abs(d["target"] - 110.5) < 1e-9
    c[57] = 151.0  # a close back above the tops: the pattern is gone
    assert cl.double(zz, c, 0.01) is None
    assert cl.double(zz, np.full(60, 140.0), 0.01, top=False) is None


def test_rsi_divergence_on_the_last_two_swing_lows():
    zz = [(10, 100.0, "L"), (25, 120.0, "H"), (40, 95.0, "L")]
    rsi = np.full(60, 50.0)
    rsi[10], rsi[40] = 25.0, 35.0
    assert cl.divergence(zz, rsi, 60)["kind"] == "bullish"
    rsi[40] = 20.0  # RSI made a lower low too: no divergence
    assert cl.divergence(zz, rsi, 60) is None
