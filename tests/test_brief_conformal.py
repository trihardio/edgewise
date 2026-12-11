"""Adaptive conformal bands (brief/conformal.py): coverage under drift, delayed feedback, no lookahead."""

import numpy as np

from edgewise.brief import conformal as cf


def _stream(n=4000, scale=2.0, seed=1):
    rng = np.random.default_rng(seed)
    y = rng.normal(0, scale, n)
    lo, hi = np.full(n, -1.2816), np.full(n, 1.2816)  # an 80% band for a unit normal, too narrow for scale 2
    t = np.arange(n, dtype=float)
    return t, y, lo, hi


def test_scores_inside_and_outside():
    s = cf.scores([-1, -1, -1], [1, 1, 1], [0.0, 2.0, -3.0])
    assert s[0] <= 0 and np.isclose(s[1], 0.5) and np.isclose(s[2], 1.0)
    # the IHSG's joint band: the low must stay above lo and the high below hi
    assert cf.scores([-0.02], [0.02], [-0.01], [0.03])[0] > 0
    assert cf.scores([-0.02], [0.02], [-0.01], [0.01])[0] <= 0
    lo, hi = cf.adjust([-1.0], [1.0], [0.5])
    assert lo[0] == -2.0 and hi[0] == 2.0


def test_tracking_restores_the_stated_rate():
    t, y, lo, hi = _stream()
    s = cf.scores(lo, hi, y)
    assert (s <= 0).mean() < 0.6  # the model's band holds about half
    for method, param in (("qt", 0.1), ("aci", 0.02)):
        q, st = cf.track(t, t + 1, s, 0.8, method, param, window=500)
        held = (s <= q)[500:]
        assert abs(held.mean() - 0.8) < 0.02, (method, held.mean())
        assert st["n"] == len(t) - 1 or st["n"] == len(t)


def test_delayed_feedback_and_no_lookahead():
    t, y, lo, hi = _stream(600)
    s = cf.scores(lo, hi, y)
    q, _ = cf.track(t, t + 4, s, 0.8, "qt", 0.1)
    assert np.all(q[:4] == 0) and q[4] != 0  # the first outcome is known 4 steps after its band
    y2 = y.copy()
    y2[400:] = 100.0  # a different future must not change any band issued before it was known
    q2, _ = cf.track(t, t + 4, cf.scores(lo, hi, y2), 0.8, "qt", 0.1)
    assert np.array_equal(q[:404], q2[:404]) and not np.array_equal(q[404:], q2[404:])


def test_state_continues_a_replay():
    t, y, lo, hi = _stream(1000)
    s = cf.scores(lo, hi, y)
    whole, _ = cf.track(t, t + 1, s, 0.8, "aci", 0.02, window=200)
    first, st = cf.track(t[:500], t[:500] + 1, s[:500], 0.8, "aci", 0.02, window=200, now=t[499] + 1)
    rest, _ = cf.track(t[500:], t[500:] + 1, s[500:], 0.8, "aci", 0.02, window=200, state=st)
    assert np.allclose(np.r_[first, rest], whole)


def test_wilson_interval():
    lo, hi = cf.wilson(8, 10)
    assert 0.49 < lo < 0.5 and 0.94 < hi < 0.95
    assert cf.wilson(0, 0) is None
