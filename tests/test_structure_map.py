import numpy as np
import pandas as pd

from edgewise.research import structure_map as sm


def bars(n=300, seed=7):
    rng = np.random.default_rng(seed)
    c = 1000 + np.cumsum(rng.normal(0, 12, n)) + 150 * np.sin(np.arange(n) / 18)
    o = np.concatenate(([c[0]], c[:-1]))
    h, lo = np.maximum(o, c) + rng.uniform(1, 9, n), np.minimum(o, c) - rng.uniform(1, 9, n)
    idx = pd.date_range("2026-01-01", periods=n, freq="1D", tz="UTC")
    return pd.DataFrame({"open": o, "high": h, "low": lo, "close": c, "volume": 1e6}, index=idx)


def test_swings_and_breaks_do_not_repaint_when_bars_arrive():
    d = bars()
    h, lo, c = (d[k].to_numpy() for k in ("high", "low", "close"))
    ph, pl = sm.pivots(h, True), sm.pivots(lo, False)
    full = sm.breaks(c, h, lo, ph, pl)
    assert ph and pl and full
    for cut in (120, 200, 260):
        ph_c, pl_c = sm.pivots(h[:cut], True), sm.pivots(lo[:cut], False)
        assert ph_c == [j for j in ph if j + sm.N < cut] and pl_c == [j for j in pl if j + sm.N < cut]  # a swing is known N bars later
        assert sm.breaks(c[:cut], h[:cut], lo[:cut], ph_c, pl_c) == [e for e in full if e["bar"] < cut]


def test_a_break_uses_only_a_swing_already_confirmed():
    d = bars()
    h, lo, c = (d[k].to_numpy() for k in ("high", "low", "close"))
    for e in sm.breaks(c, h, lo, sm.pivots(h, True), sm.pivots(lo, False)):
        assert e["bar"] >= e["swing"] + sm.N
        assert c[e["bar"]] > e["price"] if e["dir"] == "up" else c[e["bar"]] < e["price"]


def test_compute_returns_every_layer_inside_the_window():
    d = bars(500)
    r = sm.compute(d, 250)
    t0, t1 = int(d.index[-250].timestamp()), int(d.index[-1].timestamp())
    assert {s["layer"] for s in r["drawings"]} >= set(sm.LAYERS) - {"trend"}  # a trend line needs rising lows or falling highs
    for s in r["drawings"]:
        assert s["points"] and all(t0 <= p["t"] <= t1 for p in s["points"])
    assert all(len(v) == 250 for v in r["ma"].values()) and r["ma"]["200"][0] is not None  # warmed up by earlier rows
    assert r["summary"]["trend"] in ("up", "down", "mixed") and r["summary"]["last_break"]["kind"] in ("BOS", "CHoCH")
    close = float(d["close"].iloc[-1])
    for z in r["zones"]:
        assert z["touches"] >= 2 and z["low"] < z["high"]
        assert (z["low"] > close) if z["side"] == "resistance" else (z["high"] < close) if z["side"] == "support" else True


def test_a_short_history_still_works():
    r = sm.compute(bars(70), 250)
    assert len(r["ma"]["20"]) == 70 and r["ma"]["200"] == [None] * 70
