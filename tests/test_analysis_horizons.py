"""The forecast block of Stock analysis and Coin analysis."""

from types import SimpleNamespace

import numpy as np
import pandas as pd

from lemma.research import coin, stock
from lemma.screener.hunt import idx_tick

BOUNDS = ("lo80", "lo50", "mid", "hi50", "hi80")


def _ctx(close: pd.Series, volume: float = 1e6) -> SimpleNamespace:
    cols = {"raw_close": close, "close": close / 2, "volume": close * 0 + volume, "value": close * volume}
    return SimpleNamespace(p={k: v.to_frame("AAAA") for k, v in cols.items()}, names={"AAAA": "A Company"})


def _prices(n: int = 900, start: float = 1500) -> pd.Series:
    walk = np.exp(np.cumsum(np.random.default_rng(5).normal(0, 0.02, n)))
    return pd.Series((start * walk).round(3), pd.bdate_range("2023-01-02", periods=n))


def test_a_stock_forecast_is_in_screen_prices_on_real_ticks():
    c = _prices().round()  # `close` is half of it: the split-adjusted series must come back to the screen's price
    out = stock.horizons(_ctx(c), "AAAA", len(c) - 1)
    assert out["price"] == c.iloc[-1] and out["name"] == "A Company"
    for r in out["rows"]:
        assert r["call"] is None and [r[k] for k in BOUNDS] == sorted(r[k] for k in BOUNDS)
        assert r["lo80"] < out["price"] < r["hi80"]
        assert all(r[k] % idx_tick(r[k]) == 0 and r[k] >= 1 for k in BOUNDS)
    m = next(r for r in out["rows"] if r["span"] == "1m")
    assert f"{m['lo80']:,.0f}" in out["verdict"]


def test_no_forecast_for_a_new_or_a_dead_stock():
    c = _prices()
    assert stock.horizons(_ctx(c.iloc[:80]), "AAAA", 79) is None
    assert stock.horizons(_ctx(c, volume=0), "AAAA", len(c) - 1) is None
    assert stock.horizons(_ctx(c), "AAAA", len(c) - 30) is None  # its last trade is not the newest session: delisted
    ctx = _ctx(c)
    ctx.p["volume"].iloc[-1] = 0
    assert stock.horizons(ctx, "AAAA", len(c) - 1) is None


def test_a_token_swap_starts_the_history_again():
    c = _prices(900, 2.0)
    c.index = pd.date_range("2024-01-01", periods=900)
    swapped = pd.concat([c.iloc[:500] * 50, c.iloc[505:]])  # five days without trading, then a fiftieth of the price
    a, b = (coin.horizons("BINANCE:AAAUSDT", s.to_frame("close")) for s in (swapped, c.iloc[505:]))
    assert [r["hi80"] for r in a["rows"]] == [r["hi80"] for r in b["rows"]]


def test_a_coin_forecast_for_an_old_and_a_two_month_old_coin():
    c = _prices(1100, 2.0) / 1e6
    c.index = pd.date_range("2023-12-01", periods=1100)
    old = coin.horizons("BINANCE:AAAUSDT", c.to_frame("close"))
    young = coin.horizons("BINANCE:AAAUSDT", c.iloc[-60:].to_frame("close"))
    assert [r["span"] for r in old["rows"]] == ["1d", "1w", "1m", "3m", "1y"]
    assert [r["span"] for r in young["rows"]] == ["1d", "1w", "1m"]
    for r in old["rows"] + young["rows"]:
        assert 0 < r["lo80"] < c.iloc[-1] < r["hi80"] and r["call"] is None
