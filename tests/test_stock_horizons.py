"""IDX stock forecasts: split adjustment, groups, and signals that never read past their own row."""
import numpy as np
import pandas as pd

from lemma.research import stock_horizons as sh


def _long(n=320, seed=1):
    rng, days = np.random.default_rng(seed), pd.bdate_range("2024-01-01", periods=n)
    out = []
    for code in ("AAAA", "BBBB", "CCCC"):
        c = 1000 * np.exp(np.cumsum(rng.normal(0, .02, n)))
        prev = np.r_[c[0], c[:-1]]
        if code == "BBBB":  # a 10 for 1 split on day 200: the exchange's reference price is a tenth of the last close
            c[200:] /= 10
            prev[200:] = np.r_[c[199] / 10, c[200:-1]]
        v = rng.integers(1000, 9000, n) * 100.0
        out.append(pd.DataFrame({"date": days, "code": code, "prev": prev, "close": c, "volume": v, "value": v * c,
                                 "fbuy": v * .3, "fsell": v * .1}))
    return pd.concat(out, ignore_index=True)


def test_split_leaves_no_jump():
    m = sh.panel(_long())
    assert m["x"]["BBBB"].diff().abs().max() < .15
    assert np.isclose(np.exp(m["x"]["BBBB"].iloc[-1]), m["raw"]["BBBB"].iloc[-1])  # the last price is the real one


def test_signals_use_only_the_past():
    long = _long()
    ihsg = pd.Series(np.linspace(7000, 7500, 320), pd.bdate_range("2024-01-01", periods=320))
    cut = long["date"].unique()[280]
    full, part = sh.extra_signals(sh.panel(long), ihsg), sh.extra_signals(sh.panel(long[long["date"] <= cut]), ihsg[:cut])
    assert set(full) == {*sh.EXTRA, *sh.MARKET}
    for k in full:
        a, b = np.asarray(full[k].loc[cut], float), np.asarray(part[k].loc[cut], float)
        assert np.isfinite(b).all(), k
        assert np.allclose(a, b), k
    assert np.allclose(full["fnet20"].iloc[-1], .2)  # bought 30%, sold 10% of the shares traded


def test_groups():
    assert list(sh.family_of([5e8, 5e9, 5e10], [100, 100, 100], [.03] * 3, "liq")) == ["small", "mid", "large"]
    assert list(sh.family_of([5e8, 5e10], [50, 50], [.03] * 2, "liq_floor")) == ["floor", "floor"]
    assert list(sh.family_of([np.nan] * 3, [100] * 3, [.01, .03, .05], "vol")) == ["calm", "middle", "wild"]
    assert len(sh.family_of(5e9, 100, .03)) == 1
