"""btc(): the BTC market factor in the strategy DSL (strategies/expr.py _btc). Offline: BTC bars are synthetic."""

import numpy as np
import pandas as pd
import pytest

from edgewise.data.market import synthetic
from edgewise.strategies import expr as ex
from edgewise.strategies.expr import Evaluator


def _coin(n=600, tf="1h", name="ETH"):
    df = synthetic(name, tf, n=n, start="2025-01-01")
    df.attrs["symbol"] = f"BINANCE:{name}USDT"
    return df


@pytest.fixture
def btc_source(monkeypatch):
    """The BTC loader returns a synthetic BTC frame; `cut` (a time) drops BTC bars stamped after it."""
    full = synthetic("BTCREF", "1h", n=2000, start="2024-12-01")
    state = {"cut": None}

    def fake(tf, start, end):
        return full if state["cut"] is None else full[full.index <= state["cut"]]
    monkeypatch.setattr(ex, "_btc_bars", fake)
    return full, state


@pytest.mark.parametrize("rule", ["close > sma(close, 200)", "rsi(close, 14)", "roc(close, 24)"])
def test_value_at_t_ignores_btc_bars_after_t(btc_source, rule):
    _, state = btc_source
    coin = _coin()
    whole = Evaluator(coin).eval(f"btc('{rule}')")
    for k in (250, 400, 599):
        state["cut"] = coin.index[k]  # BTC bars after this coin bar do not exist yet
        part = Evaluator(coin).eval(f"btc('{rule}')")
        state["cut"] = None
        a, b = whole.iloc[k], part.iloc[k]
        if isinstance(a, (bool, np.bool_)) or isinstance(b, (bool, np.bool_)):
            assert bool(a) == bool(b), f"btc('{rule}') leaks BTC bars after bar {k}"
        else:
            assert (pd.isna(a) and pd.isna(b)) or np.isclose(a, b), f"btc('{rule}') leaks at bar {k}: {a} vs {b}"


def test_bar_reads_the_btc_bar_with_the_same_stamp_or_the_one_before(monkeypatch):
    full = synthetic("BTCREF", "1h", n=2000, start="2024-12-01")
    t5, t4 = pd.Timestamp("2025-01-03 05:00", tz="UTC"), pd.Timestamp("2025-01-03 04:00", tz="UTC")
    gap = full.drop(index=[t5])  # BTC has no 05:00 bar
    monkeypatch.setattr(ex, "_btc_bars", lambda tf, start, end: gap)
    coin = _coin()
    got = Evaluator(coin).eval("btc('close')")
    assert got.loc[coin.index[50]] == pytest.approx(full.loc[coin.index[50], "close"])  # same stamp
    assert got.loc[t5] == pytest.approx(full.loc[t4, "close"])  # the 04:00 bar (closed before), never 06:00


def test_btc_reads_its_own_bars_and_bad_bar_size_is_refused():
    btc = synthetic("BTC", "4h", n=300)
    btc.attrs["symbol"] = "BINANCE:BTCUSDT"
    assert (Evaluator(btc).eval("btc('close')") == btc["close"]).all()
    weekly = synthetic("X", "1w", n=50)
    weekly.attrs["symbol"] = "BINANCE:ETHUSDT"
    with pytest.raises(ex.ExprError):
        Evaluator(weekly).eval("btc('close')")
