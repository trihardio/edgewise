"""basis(n) and listing_age() in the strategy DSL (strategies/expr.py, crypto round 7): no value at bar t may use a
premium hour that closed after t's close, and the values match their written definitions. Offline: the premium series
and the listing day are patched in."""

import io
import json

import numpy as np
import pandas as pd
import pytest

from edgewise.data.market import synthetic
from edgewise.strategies import expr as ex
from edgewise.strategies.expr import Evaluator


def _coin(n=120, tf="1d", name="ETH", start="2023-01-01"):
    df = synthetic(name, tf, n=n, start=start)
    df.attrs["symbol"] = f"BINANCE:{name}USDT"
    return df


def _hours(start="2022-12-01", n=24 * 200, seed=1):
    t = pd.date_range(start, periods=n, freq="1h", tz="UTC")
    return pd.Series(0.001 * np.random.default_rng(seed).standard_normal(n), index=t)


@pytest.fixture
def prem(monkeypatch):
    """A fixed hourly premium series; `cut` (a time) hides the hours that closed after it."""
    full, state = _hours(), {"cut": None}
    monkeypatch.setattr(ex, "_premium_closes", lambda s, a, b: full if state["cut"] is None
                        else full[full.index + pd.Timedelta("1h") <= state["cut"]])
    ex._PREM_MEMO.clear()
    yield full, state
    ex._PREM_MEMO.clear()


@pytest.mark.parametrize("tf", ["1d", "4h"])
def test_basis_uses_only_hours_closed_by_the_bar_close(prem, tf):
    _, state = prem
    coin = _coin(tf=tf, n=150)
    whole = Evaluator(coin).eval("basis(1)")
    step = coin.index[1] - coin.index[0]
    for k in (30, 75, 140):
        state["cut"] = coin.index[k] + step  # only hours closed by bar k's close exist
        ex._PREM_MEMO.clear()
        part = Evaluator(coin).eval("basis(1)")
        assert np.allclose(part.iloc[: k + 1], whole.iloc[: k + 1], equal_nan=True)
        state["cut"] = None


def test_basis_is_the_mean_of_the_hours_inside_the_window_in_percent(prem):
    full, _ = prem
    coin = _coin()
    got = Evaluator(coin).eval("basis(2)")
    for t in coin.index[10::17]:
        close = t + pd.Timedelta("1D")
        ct = full.index + pd.Timedelta("1h")
        want = 100 * full[(ct > close - pd.Timedelta(days=2)) & (ct <= close)].mean()
        assert got[t] == pytest.approx(want)
    last = Evaluator(coin).eval("basis(1 / 24)")
    t = coin.index[50]
    assert last[t] == pytest.approx(100 * full[t + pd.Timedelta("23h")])  # the day's last hour, 23:00 to 24:00


def test_basis_is_nan_without_a_perp_or_before_its_history(monkeypatch):
    ex._PREM_MEMO.clear()
    monkeypatch.setattr(ex, "_premium_closes", lambda s, a, b: None)
    assert Evaluator(_coin()).eval("basis(1)").isna().all()
    late = _hours(start="2023-03-01")
    ex._PREM_MEMO.clear()
    monkeypatch.setattr(ex, "_premium_closes", lambda s, a, b: late)
    got = Evaluator(_coin()).eval("basis(1)")
    assert got[:"2023-02-27"].isna().all() and got["2023-03-02":].notna().all()
    ex._PREM_MEMO.clear()


class _Reply(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def test_flat_hours_are_not_readings_and_perps_map_like_funding(monkeypatch):
    asked = []
    k = lambda t, hi, lo, c: [t, "0", str(hi), str(lo), str(c), "0", t + 3_599_999, "0", 0, "0", "0", "0"]
    rows = [k(0, 0.002, 0.001, 0.0015), k(3_600_000, 0.0, 0.0, 0.0), k(7_200_000, 0.003, 0.001, 0.002)]

    def fake(req, timeout):
        asked.append(req.full_url)
        if "symbol=PEPEUSDT" in req.full_url:
            raise ValueError("no such perp")
        return _Reply(json.dumps(rows).encode())

    monkeypatch.setattr(ex.binance_budget, "urlopen", fake)
    got = ex._premium_closes("BINANCE:PEPEUSDT", "1970-01-01", None)
    assert list(got) == [0.0015, 0.002]  # the flat hour is dropped
    assert "symbol=1000PEPEUSDT" in asked[-1] and "interval=1h" in asked[-1]


def _starts(*days):
    return np.asarray([np.datetime64(d, "ns") for d in days])


def test_listing_age_counts_days_from_the_listing_day(monkeypatch):
    monkeypatch.setattr(ex, "_spot_start", lambda s: _starts("2023-02-10"))
    got = Evaluator(_coin()).eval("listing_age()")
    assert got[:"2023-02-09"].isna().all()
    assert got["2023-02-10"] == 0 and got["2023-03-06"] == 24
    rule = Evaluator(_coin()).eval("listing_age() >= 10 and listing_age() <= 24")
    assert list(rule[rule].index.strftime("%m-%d")) == [f"02-{d}" for d in range(20, 29)] + [f"03-0{d}" for d in range(1, 7)]


def test_the_listing_day_is_the_spot_pairs_first_bar(monkeypatch):
    """One request for the pair's first daily bar: a later halt or token swap can never restart the count (edge critic,
    round 7). A perp reads its coin's spot pair; "no such pair" is an answer and is kept."""
    import urllib.error

    ex._LISTINGS.clear()
    asked, first = [], 1_700_000_000_000

    def fake(req, timeout):
        asked.append(req.full_url)
        if "NOPEUSDT" in req.full_url or "symbol=1000PEPEUSDT&" in req.full_url:
            raise urllib.error.HTTPError(req.full_url, 400, "Invalid symbol.", None, None)
        if "symbol=1000BONKUSDT&" in req.full_url:
            raise urllib.error.URLError("busy")
        return _Reply(json.dumps([[first, "1", "1", "1", "1"]]).encode())

    monkeypatch.setattr(ex.binance_budget, "urlopen", fake)
    got = ex._spot_start("BINANCE:1000PEPEUSDT.P")  # no spot pair of that name, so the coin's own pair is asked next
    assert "symbol=1000PEPEUSDT&" in asked[0] and "symbol=PEPEUSDT&" in asked[1] and len(asked) == 2
    assert "startTime=0&limit=1" in asked[1]
    assert list(got) == list(_starts(pd.Timestamp(first, unit="ms")))
    assert ex._spot_start("BINANCE:PEPEUSDT") is got and len(asked) == 2  # read once a day
    assert ex._spot_start("BINANCE:1000PEPEUSDT.P") is got and len(asked) == 2  # "no such pair" is kept too
    assert ex._spot_start("BINANCE:NOPEUSDT.P") is None and ex._spot_start("BINANCE:NOPEUSDT") is None
    assert sum("NOPEUSDT" in u for u in asked) == 1
    # A spot pair that carries the prefix itself (1000SATS, 1000CAT, 1000CHEEMS, 1MBABYDOGE) is found under its own
    # name: stripping the prefix first asked for SATSUSDT, which Binance does not list (crypto round 11).
    sats = ex._spot_start("BINANCE:1000SATSUSDT.P")
    assert list(sats) == list(got) and "symbol=1000SATSUSDT&" in asked[-1]
    assert not any("symbol=SATSUSDT&" in u for u in asked)
    # A failed request for the perp's own name is not an answer: the coin's own pair still gives the day.
    bonk = ex._spot_start("BINANCE:BONKUSDT")
    assert ex._spot_start("BINANCE:1000BONKUSDT.P") is bonk and "1000BONKUSDT" not in str(list(ex._LISTINGS))
    ex._LISTINGS.clear()
