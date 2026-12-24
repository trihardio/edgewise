"""VIX regime statistics and dealer gamma exposure (src/lemma/quant/vix.py, gex.py)."""

import numpy as np
import pandas as pd
import pytest

from lemma.data.market import DataError
from lemma.quant import gex, vix


def test_handle_buckets_use_the_whole_number():
    assert vix.handle(11.99) == ("<12", "Very calm")
    assert vix.handle(12.0)[0] == "12-15"
    assert vix.handle(19.99)[0] == "16-19"
    assert vix.handle(26.36)[0] == "26-35"
    assert vix.handle(36.0)[0] == "35+"


def test_stats_on_constant_vol_market():
    # S&P 500 path with 16% daily-scaled vol and VIX fixed at 20: options overprice realised vol by ~4 points
    rng = np.random.default_rng(1)
    idx = pd.bdate_range("2000-01-03", periods=3000)
    spx = pd.Series(100 * np.exp(np.cumsum(rng.normal(0, 0.16 / np.sqrt(252), len(idx)))), idx)
    vx = pd.Series(20.0, idx)
    s = vix.stats(vx, spx)
    assert abs(s["vrp_mean"] - 4) < 0.6
    assert s["vix_above_rv"] > 0.9
    # implied 1-sd daily move is 20/sqrt(252); realised moves are 0.8x that, so more than 68% fall inside
    assert 0.75 < s["inside_1sd"] < 0.86
    assert [h["handle"] for h in s["handles"]] == ["20-25"]


def test_a_missing_minor_index_does_not_blank_the_vix_panels(monkeypatch):
    idx = pd.bdate_range("2020-01-01", periods=400)
    down = {"^SKEW", "^VVIX"}

    def closes(symbol):
        if symbol in down:
            raise DataError("Yahoo returned no daily bars")
        return pd.Series(20 + np.sin(np.arange(400.0) + len(symbol)), idx)
    monkeypatch.setattr(vix, "closes", closes)
    out = vix.build()
    assert "SKEW" not in out["now"] and out["now"]["VIX9D"] and out["series"]["VVIX"] == [] and out["series"]["VIX"]
    down.add("^VIX3M")  # the term structure needs this one
    with pytest.raises(DataError):
        vix.build()


def test_gex_sign_follows_the_dealer_assumption():
    k, t, iv, oi = np.array([100.0]), np.array([30 / 365]), np.array([0.2]), np.array([1000.0])
    assert gex.dollar_gex(100, k, t, iv, oi, np.array([1.0]))[0] > 0  # dealer long the call
    assert gex.dollar_gex(100, k, t, iv, oi, np.array([-1.0]))[0] < 0  # dealer short the put


def test_gex_matches_hand_calculation():
    # ATM, S=K=100, sigma=0.2, T=0.25: d1 = 0.05, gamma = phi(0.05) / (100 * 0.1) = 0.039844
    g = gex.gamma(100.0, np.array([100.0]), np.array([0.25]), np.array([0.2]))[0]
    assert abs(g - 0.0398444) < 1e-6
    usd = gex.dollar_gex(100.0, np.array([100.0]), np.array([0.25]), np.array([0.2]), np.array([10.0]), np.array([1.0]))[0]
    assert abs(usd - g * 10 * 100 * 100 * 100 * 0.01) < 1e-9


def test_zero_gamma_sits_between_put_and_call_strikes():
    # puts at 95 (dealer short gamma) and calls at 105 (long), equal size: the flip is near 100
    k = np.array([95.0, 105.0])
    t, iv, oi = np.full(2, 30 / 365), np.full(2, 0.2), np.full(2, 1000.0)
    z = gex.zero_gamma(100.0, k, t, iv, oi, np.array([-1.0, 1.0]))
    assert z is not None and 99 < z < 101
    assert gex.zero_gamma(100.0, k, t, iv, oi, np.array([1.0, 1.0])) is None  # all long gamma: no flip


def test_build_rejects_a_blanked_chain():
    df = pd.DataFrame({"k": [100.0], "oi": [5.0], "iv": [0.2], "side": ["C"], "expiry": ["2026-12-18"], "dte": [23]})
    with pytest.raises(DataError, match="too little open interest"):
        gex.build(df, 100.0)


def test_nasdaq_chain_parses_occ_symbols_and_drops_other_roots(monkeypatch):
    from datetime import date

    rows = [
        {"expirygroup": "December 18, 2026", "drillDownURL": None},  # expiry header row
        {"drillDownURL": "/market-activity/index/ndx/option-chain/call-put-options/ndx---261218c27000000",
         "c_Openinterest": "1,250", "p_Openinterest": "--"},
        {"drillDownURL": "/market-activity/index/ndx/option-chain/call-put-options/ndxp--261204c26500000",
         "c_Openinterest": "10", "p_Openinterest": "2,000"},
        {"drillDownURL": "/market-activity/index/ndx/option-chain/call-put-options/xndx-261218c00270000",
         "c_Openinterest": "99", "p_Openinterest": "99"},  # mini-NDX root: not this book
    ]
    payload = {"data": {"lastTrade": "LATEST INDEX VALUE: 26,214.17 (AS OF NOV 24, 2026)", "table": {"rows": rows}}}
    monkeypatch.setattr(gex, "get_json", lambda url, params: payload)
    monkeypatch.setattr(gex, "surface_iv", lambda k, d, s: (np.full(len(k), 0.3), "test"))
    spot, df, _ = gex.nasdaq_rows("NDX", date(2026, 11, 25), ("NDX", "NDXP"))
    assert spot == 26214.17
    got = {(r.k, r.side, r.expiry, r.dte): r.oi for r in df.itertuples()}
    assert got == {(27000.0, "C", "2026-12-18", 23): 1250.0, (26500.0, "C", "2026-12-04", 9): 10.0,
                   (26500.0, "P", "2026-12-04", 9): 2000.0}
