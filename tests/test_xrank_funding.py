"""xrank() and funding() in the strategy DSL (strategies/expr.py, crypto round 2): no value at bar t may use peer
bars or funding settlements from after t's close. Offline: peers and funding are synthetic and patched in."""

import numpy as np
import pandas as pd
import pytest

from edgewise.data.market import synthetic
from edgewise.strategies import expr as ex
from edgewise.strategies.expr import Evaluator


def _coin(n=400, tf="1d", name="ETH"):
    df = synthetic(name, tf, n=n, start="2023-01-01")
    df.attrs["symbol"] = f"BINANCE:{name}USDT"
    return df


@pytest.fixture
def peers(monkeypatch):
    """Three peer coins; `cut` (a time) drops their bars stamped after it."""
    full = {f"BINANCE:{c}USDT": synthetic(c, "1d", n=600, start="2022-06-01") for c in ("AAA", "BBB", "CCC")}
    state = {"cut": None, "members": None}
    monkeypatch.setattr(ex, "_peer_set", lambda df, tf: state["members"] or list(full))
    monkeypatch.setattr(ex, "_peer_bars", lambda s, tf, a, b: full[s] if state["cut"] is None
                        else full[s][full[s].index <= state["cut"]])
    ex._XR_MEMO.clear()
    yield full, state
    ex._XR_MEMO.clear()


def test_xrank_ignores_peer_bars_after_t(peers):
    _, state = peers
    coin = _coin()
    whole = Evaluator(coin).eval("xrank('roc(close, 14)')")
    for k in (100, 250, 399):
        ex._XR_MEMO.clear()
        state["cut"] = coin.index[k]
        part = Evaluator(coin.iloc[: k + 1]).eval("xrank('roc(close, 14)')")
        state["cut"] = None
        assert whole.iloc[k] == part.iloc[k], f"xrank leaks peer bars after bar {k}"


def test_xrank_counts_peers_above_and_respects_membership(peers):
    full, state = peers
    coin = _coin()
    got = Evaluator(coin).eval("xrank('roc(close, 14)')")
    own = Evaluator(coin).eval("roc(close, 14)")
    t = coin.index[200]
    above = sum(Evaluator(b).eval("roc(close, 14)").get(t, np.nan) > own[t] for b in full.values())
    assert got[t] == 1 + above
    # a month where the coin is not a member reads NaN; a month with no peers ranks it first
    month = f"{t:%Y-%m}"
    state["members"] = {month: ["BINANCE:ETHUSDT"]}
    ex._XR_MEMO.clear()
    only = Evaluator(coin).eval("xrank('roc(close, 14)')")
    assert only[t] == 1 and np.isnan(only[coin.index[0]])


def _rates(start="2022-06-01", n=3000):
    t = pd.date_range(start, periods=n, freq="8h", tz="UTC")
    return pd.Series(0.0001 + 0.0002 * np.sin(np.arange(n) / 20), index=t)


def test_funding_uses_settlements_strictly_before_the_close(monkeypatch):
    rates = _rates()
    state = {"cut": None}
    monkeypatch.setattr(ex, "_funding_rates", lambda s, a, b: rates if state["cut"] is None
                        else rates[rates.index < state["cut"]])
    ex._FUND_MEMO.clear()
    coin = _coin()
    whole = Evaluator(coin).eval("funding(7)")
    for k in (50, 200, 399):
        ex._FUND_MEMO.clear()
        state["cut"] = coin.index[k] + pd.Timedelta("1D")  # settlements at or after bar k's close do not exist yet
        part = Evaluator(coin).eval("funding(7)")
        state["cut"] = None
        assert np.isclose(whole.iloc[k], part.iloc[k]), f"funding leaks settlements after bar {k}"
    # the value is the mean per-8h rate (in %) of the 21 settlements in the 7 days before the close
    k = 300
    close = coin.index[k] + pd.Timedelta("1D")
    win = rates[(rates.index >= close - pd.Timedelta("7D")) & (rates.index < close)]
    assert len(win) == 21 and np.isclose(whole.iloc[k], 100 * win.sum() / 21)
    ex._FUND_MEMO.clear()


def test_funding_is_nan_without_a_perp_or_before_its_history(monkeypatch):
    monkeypatch.setattr(ex, "_funding_rates", lambda s, a, b: None)
    ex._FUND_MEMO.clear()
    assert Evaluator(_coin()).eval("funding(7)").isna().all()
    late = _rates(start="2023-06-01")
    monkeypatch.setattr(ex, "_funding_rates", lambda s, a, b: late)
    ex._FUND_MEMO.clear()
    got = Evaluator(_coin()).eval("funding(7)")
    assert got[got.index < pd.Timestamp("2023-06-07", tz="UTC")].isna().all() and got.iloc[-1] == got.iloc[-1]
    ex._FUND_MEMO.clear()
