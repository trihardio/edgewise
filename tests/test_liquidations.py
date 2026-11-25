"""Estimated liquidation map (src/edgewise/data/liquidations.py): placement, wiping and closing rules."""

import numpy as np

from edgewise.data import liquidations as liq


def _map():
    return liq.LiqMap(50.0, 200.0)


def test_new_open_interest_lands_at_each_leverage_tier():
    m = _map()
    m.step(high=100.0, low=100.0, close=100.0, d_oi=10.0, oi_prev=100.0)
    for lev, w in liq.LEVERAGE.items():
        assert np.isclose(m.long[m.bin(100 * (1 - 1 / lev + liq.MM))], 10 * w)
        assert np.isclose(m.short[m.bin(100 * (1 + 1 / lev - liq.MM))], 10 * w)
    assert np.isclose(m.long.sum(), 10) and np.isclose(m.short.sum(), 10)  # one long and one short per contract


def test_trading_through_a_level_wipes_it_and_only_it():
    m = _map()
    m.step(100.0, 100.0, 100.0, 10.0, 100.0)  # longs at ~90.5, 96.5, 98.5, 99.5 (10x..100x)
    m.step(high=100.0, low=98.0, close=99.0, d_oi=0.0, oi_prev=110.0)  # dips to 98: 100x and 50x longs gone
    assert m.long[m.bin(99.5)] == 0 and m.long[m.bin(98.5)] == 0
    assert m.long[m.bin(96.5)] > 0 and m.long[m.bin(90.5)] > 0
    assert np.isclose(m.short.sum(), 10)  # no high reached any short level


def test_falling_open_interest_shrinks_every_level_in_proportion():
    m = _map()
    m.step(100.0, 100.0, 100.0, 10.0, 100.0)
    m.step(100.0, 100.0, 100.0, -55.0, 110.0)  # half the open interest closes
    assert np.isclose(m.long.sum(), 5) and np.isclose(m.short.sum(), 5)
