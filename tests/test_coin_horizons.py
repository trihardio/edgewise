"""One coin's forecast inputs: short histories, the record key, and coin.json in the shape horizons.view reads."""
import json

import numpy as np
import pandas as pd
import pytest

from lemma.brief import horizons as hz
from lemma.research import coin_horizons as ch

COINS = json.loads((hz.CONFIG / "coin.json").read_text(encoding="utf-8"))


def _close(n, vol=.05, seed=1):
    return pd.Series(np.exp(np.cumsum(np.random.default_rng(seed).normal(0, vol, n))), pd.date_range("2026-01-01", periods=n))


def test_parts_fill_only_the_young_days():
    x = hz.level(_close(400))
    p, raw = ch.parts(x, .0046, 60), hz.parts(x)
    pd.testing.assert_frame_equal(p.iloc[ch.YOUNG:], raw.iloc[ch.YOUNG:])
    own = (x.diff() ** 2).iloc[:60].mean()
    assert np.allclose(p.iloc[59][ch.LONG].astype(float), (own * 60 + .0046 * 60) / 120)
    assert np.isclose(p["fast"].iloc[59], raw["fast"].iloc[59])


def test_parts_never_read_ahead():
    x = hz.level(_close(300))
    pd.testing.assert_series_equal(ch.parts(x, .0046, 60).iloc[80], ch.parts(x.iloc[:81], .0046, 60).iloc[-1])


def test_a_60_day_coin_keeps_the_spans_that_held():
    got = ch.inputs(_close(60), COINS)
    assert got["key"] == "young" and list(got["family"]["spans"]) == COINS["young"]["spans"]
    assert np.isfinite(hz.sigma(got["p"], 30, (.1, .15, "all")).iloc[-1])


@pytest.mark.parametrize(("vol", "key"), [(.03, "calm"), (.078, "usual"), (.12, "wild")])
def test_record_key_follows_volatility(vol, key):
    got = ch.inputs(_close(1210, vol), COINS)
    assert got["key"] == key and list(got["family"]["spans"]) == ["1d", "1w", "1m", "3m", "1y"]  # 3 years is dropped: its top was over 10x the price


def test_the_view_on_the_fitted_file():
    c = _close(1210)
    got = ch.inputs(c, COINS)
    v = hz.view("BINANCE:X", "X", c, got["family"], crypto=True, key=got["key"])
    assert [r["span"] for r in v["rows"]] == ["1d", "1w", "1m", "3m", "1y"]  # 3 years is dropped: its top was over 10x the price
    for r in v["rows"]:
        assert r["lo80"] < r["lo50"] < r["mid"] < r["hi50"] < r["hi80"] and r["lo80"] < v["price"] < r["hi80"] and r["call"] is None
        assert (r["p_up"] is None) == (r["span"] == "1y") and (r["judge"] == "few") == (r["span"] == "1y")
