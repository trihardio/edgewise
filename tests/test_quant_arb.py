"""quant/arb.py: the pair spread and the credit lead-lag on series whose answer is known."""

import numpy as np
import pandas as pd

from edgewise.quant import arb


def _pair(seed: int = 3) -> tuple[pd.Series, pd.Series]:
    """x a random walk; y = 0.8 x + a mean-reverting gap through 2023, then the gap starts to drift."""
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range("2016-01-01", "2026-06-30")
    lx = np.cumsum(rng.normal(0, 0.01, len(idx)))
    gap = np.zeros(len(idx))
    for i in range(1, len(idx)):
        gap[i] = 0.9 * gap[i - 1] + rng.normal(0, 0.01)
    gap += np.where(idx > "2023-12-31", np.cumsum(idx > "2023-12-31") * 0.0005, 0.0)  # the link breaks
    return pd.Series(np.exp(0.8 * lx + gap) * 100, idx), pd.Series(np.exp(lx) * 100, idx)


def test_pair_fits_then_breaks() -> None:
    y, x = _pair()
    r = arb.pair(y, x)
    assert abs(r["beta"] - 0.8) < 0.05
    assert r["p_fit"] < 0.01
    assert r["outside_fit"] < 0.08  # ± 2 sd of the fit window holds about 95% of it
    assert r["outside_after"] > 0.5  # the drift pushes the spread out of the band
    assert r["fit"]["from"] >= "2018-01-01" and r["fit"]["to"] <= "2023-12-31"


def test_rolling_p_is_causal() -> None:
    """Deleting the last year changes no rolling p-value dated before the cut."""
    y, x = _pair()
    full = dict(map(tuple, arb.pair(y, x, every=20)["p_roll"]))
    cut = y.index[-260]
    part = dict(map(tuple, arb.pair(y.loc[:cut], x.loc[:cut], every=20)["p_roll"]))
    shared = [t for t in part if t in full]
    assert len(shared) > 50
    assert all(abs(part[t] - full[t]) < 1e-9 for t in shared)


def test_credit_lags_equity() -> None:
    """The spread widens one week after the index falls, so r at k = -1 is strongly negative and k > 0 is noise."""
    rng = np.random.default_rng(5)
    fri = pd.date_range("1990-01-05", periods=1500, freq="W-FRI")
    ret = rng.normal(0, 0.02, len(fri))
    eq = pd.Series(100 * np.exp(np.cumsum(ret)), fri)
    ds = np.r_[0.0, -2.0 * ret[:-1]] + rng.normal(0, 0.005, len(fri))  # this week's spread change = -2 × last week's return
    spread = pd.Series(3 + np.cumsum(ds), fri)
    r = arb.credit(spread, eq)
    by_k = {row["k"]: row["corr"] for row in r["lags"]}
    assert by_k[-1] < -0.8
    assert max(abs(by_k[k]) for k in (1, 2, 3, 4)) < 3 * r["band"]
    assert 0 <= r["pct_now"] <= 1
