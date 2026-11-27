import numpy as np
import pandas as pd

from edgewise.quant import sectors


def _panel():
    idx = pd.bdate_range("2024-01-01", periods=120)
    rng = np.random.default_rng(1)
    cols = ["A1", "A2", "B1", "C1"]
    ret = pd.DataFrame(rng.normal(0, 0.01, (120, 4)), index=idx, columns=cols)
    prices = 100 * (1 + ret).cumprod()
    shares = pd.Series([10.0, 30.0, 40.0, 20.0], index=cols)
    caps = prices * shares  # constant shares -> weights drift with price
    return prices, caps, {"A1": "A", "A2": "A", "B1": "B", "C1": "C"}


def test_contributions_add_up_to_market_and_variance_shares_to_one():
    prices, caps, smap = _panel()
    d = sectors.daily(prices, caps, smap)
    # market return by hand: sum of cap(t-1) * ret / total cap(t-1)
    ret = prices.pct_change()
    hand = (caps.shift(1) * ret).sum(axis=1) / caps.shift(1).sum(axis=1)
    assert np.allclose(d["sector"].sum(axis=1), d["market"])
    assert np.allclose(d["market"], hand.iloc[1:])
    assert abs(sectors.variance_share(d["sector"], d["market"]).sum() - 1) < 1e-9
    assert abs(sectors.variance_share(d["stock"], d["market"]).sum() - 1) < 1e-9


def test_contribution_dict_and_known_weights():
    prices, caps, smap = _panel()
    out = sectors.contribution(prices, caps, smap, windows=(20,))
    last = out["weights"]["2024"]
    assert abs(sum(last.values()) - 1) < 1e-9
    assert abs(out["weights"]["2024"]["A"] - caps[["A1", "A2"]].iloc[-1].sum() / caps.iloc[-1].sum()) < 1e-12
    assert abs(sum(out["variance_share"].values()) - 1) < 1e-9
    assert abs(sum(out["contribution"]["last20"].values()) - out["contribution"]["market"]["last20"]) < 1e-9
    assert out["breadth"]["all"]["stocks"] == 4
    assert sectors.UNCLASSIFIED not in out["variance_share"]


def test_unlisted_stock_goes_to_unclassified_and_still_adds_up():
    prices, caps, smap = _panel()
    smap = {k: v for k, v in smap.items() if k != "C1"}
    out = sectors.contribution(prices, caps, smap)
    assert sectors.UNCLASSIFIED in out["variance_share"]
    assert abs(sum(out["variance_share"].values()) - 1) < 1e-9
