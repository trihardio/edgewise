"""Live correlation matrix (src/edgewise/quant/corr.py) and its route. No network: bars come from a stub."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from edgewise.api import lab_corr
from edgewise.quant import corr as C


def idx(n: int, tf_s: int = 60, end: str = "2026-12-04 20:59", tz: str = "UTC") -> pd.DatetimeIndex:
    return pd.date_range(end=pd.Timestamp(end, tz=tz), periods=n, freq=f"{tf_s}s")


def prices(seed: int, n: int, vol: float = 1e-3, common: np.ndarray | None = None, beta: float = 0.0) -> np.ndarray:
    rng = np.random.default_rng(seed)
    ret = rng.normal(0, vol, n) + (beta * common if common is not None else 0)
    return 100 * np.exp(np.cumsum(ret))


def test_pearson_matches_numpy_on_aligned_data():
    ix = idx(400)
    common = np.random.default_rng(0).normal(0, 1e-3, 400)
    cl = {"A": pd.Series(prices(1, 400, common=common, beta=1.0), ix), "B": pd.Series(prices(2, 400, common=common, beta=-0.7), ix),
          "C": pd.Series(prices(3, 400), ix)}
    r = C.returns_frame(cl, "1m", 120)
    corr, pairs = C.pearson(r, 60)
    assert len(r) == 120 and (pairs.to_numpy() == 120).all()
    want = np.corrcoef(np.vstack([np.diff(np.log(cl[k].to_numpy()))[-120:] for k in "ABC"]))
    np.testing.assert_allclose(corr.to_numpy(), want, atol=1e-12)
    assert corr.loc["A", "B"] < -0.3  # opposite loadings on the common move


def test_a_missing_bar_is_a_missing_return_not_a_filled_one():
    ix = idx(300)
    a = pd.Series(prices(1, 300), ix)
    b = pd.Series(prices(2, 300), ix).drop(ix[250])  # B has no bar at one minute
    c = pd.Series(prices(3, 300), ix)
    r = C.returns_frame({"A": a, "B": b, "C": c}, "1m", 250)
    # B's return at 250 and at 251 (which would span the hole) are both absent; A's are present
    assert np.isnan(r.loc[ix[250], "B"]) and np.isnan(r.loc[ix[251], "B"]) and not np.isnan(r.loc[ix[250], "A"])
    # the correlation uses only the rows where both exist, and matches numpy on exactly those
    both = r.dropna()
    assert len(both) == 250 - 2 and (len(r) - len(both)) == 2
    corr, pairs = C.pearson(r, 100)
    assert pairs.loc["A", "B"] == len(both)
    assert corr.loc["A", "B"] == pytest.approx(np.corrcoef(both["A"], both["B"])[0, 1], abs=1e-12)


def test_a_night_between_sessions_is_not_a_one_bar_return():
    day1, day2 = idx(100, end="2026-12-03 20:59"), idx(100, end="2026-12-04 20:59")
    ix = day1.append(day2)
    cl = {k: pd.Series(prices(i, 200), ix) for i, k in enumerate("AB")}
    r = C.returns_frame(cl, "1m", 250)
    assert len(r) == 198 and r.notna().all().all()  # 200 rows, 1 first, 1 across the night
    assert day2[0] not in r.index


def test_daily_bars_of_three_exchanges_land_on_one_date():
    # Yahoo stamps a day at its exchange's midnight: Jakarta 17:00 UTC the day before, New York 05:00, London 00:00
    days = pd.date_range("2026-11-02", periods=40, freq="B")
    jak = pd.Series(prices(1, 40), (days - pd.Timedelta(hours=7)).tz_localize("UTC"))
    ny = pd.Series(prices(2, 40), (days + pd.Timedelta(hours=5)).tz_localize("UTC"))
    lon = pd.Series(prices(3, 40), days.tz_localize("UTC"))
    r = C.returns_frame({"J": jak, "N": ny, "L": lon}, "1d", 60)
    assert len(r) == 39 and r.notna().all().all()


def test_the_grid_needs_most_symbols_so_a_lone_24h_market_cannot_set_the_window():
    ix = idx(300)
    stocks = {f"S{i}": pd.Series(prices(i, 100), ix[-100:]) for i in range(4)}  # four symbols trade the last 100 minutes
    btc = {"BTC": pd.Series(prices(9, 300), ix)}  # one trades all the time
    r = C.returns_frame({**stocks, **btc}, "1m", 250)
    assert r.index[0] >= ix[-100]  # 1 of 5 = 20% < 60%: the rows before the stocks opened are not in the grid


def test_crit_r_is_the_t_test_threshold():
    assert C.crit_r(120) == pytest.approx(0.1793, abs=1e-3)  # |r| > 0.179 is p < 0.05 at 120 pairs
    assert C.crit_r(60) == pytest.approx(0.2542, abs=1e-3)
    assert C.crit_r(250) == pytest.approx(0.1239, abs=1e-3)
    assert C.crit_r(3) is None


def test_cluster_order_groups_the_correlated():
    rng = np.random.default_rng(5)
    f1, f2 = rng.normal(size=500), rng.normal(size=500)
    df = pd.DataFrame({"a1": f1 + 0.2 * rng.normal(size=500), "b1": f2 + 0.2 * rng.normal(size=500),
                       "a2": f1 + 0.2 * rng.normal(size=500), "b2": f2 + 0.2 * rng.normal(size=500)})
    order = C.cluster_order(df.corr())
    pos = {c: i for i, c in enumerate(order)}
    assert abs(pos["a1"] - pos["a2"]) == 1 and abs(pos["b1"] - pos["b2"]) == 1


# ── build(): who is live, who is out, what the statistics are made of ────────────────────────────────────────────────

NOW = pd.Timestamp("2026-12-05 13:00", tz="UTC")  # a Saturday


def stub(monkeypatch, shut: set[str], now: pd.Timestamp = NOW, n: int = 1500):
    """Binance live to the last closed minute; every other symbol's last bar is Friday's close, unless in `live_extra`."""
    common = np.random.default_rng(0).normal(0, 1e-3, n)

    def fake(symbol: str, tf: str, at=None) -> C.Bars:
        seed = abs(hash(symbol)) % 997
        if symbol in shut:
            return C.Bars(None, "Yahoo Finance", "no data from yfinance")
        crypto = symbol.startswith("BINANCE:")
        end = (now - pd.Timedelta(minutes=1)).floor("min") if crypto else pd.Timestamp("2026-12-04 20:59", tz="UTC")
        ix = pd.date_range(end=end, periods=n, freq="60s")
        return C.Bars(pd.Series(prices(seed, n, common=common, beta=1.0), ix), "Binance" if crypto else "Yahoo Finance")

    monkeypatch.setattr(C, "get_bars", fake)
    monkeypatch.setattr(pd.Timestamp, "now", classmethod(lambda cls, tz=None: NOW))


def test_live_mode_leaves_out_shut_markets_and_never_shows_a_stale_r(monkeypatch):
    stub(monkeypatch, shut={"FX:USDMXN"})
    d = C.build("cross", "1m", 120, "live")
    by = {s["symbol"]: s for s in d["symbols"]}
    assert d["live_count"] == 4 and d["total"] == 30
    assert by["BINANCE:BTCUSDT"]["state"] == "live" and by["BINANCE:BTCUSDT"]["in_matrix"]
    assert by["NASDAQ:NVDA"]["state"] == "stale" and not by["NASDAQ:NVDA"]["in_matrix"]
    assert by["FX:USDMXN"]["state"] == "none" and by["FX:USDMXN"]["error"] and by["FX:USDMXN"]["why_out"] == "no data"
    assert by["NASDAQ:NVDA"]["why_out"] == "market shut or feed stopped" and by["BINANCE:BTCUSDT"]["why_out"] is None
    assert d["labels"] == ["ADA", "AVAX", "BTC", "SOL"] and len(d["matrix"]) == 4
    assert d["stats"]["pairs"] == 6 and 0 < d["stats"]["mean_abs"] <= 1
    inv = d["stats"]["inverse"]  # None when no pair is negative
    assert inv is None or (inv["r"] < 0 and d["stats"]["strongest"]["r"] >= inv["r"])


def test_session_mode_uses_the_latest_window_most_symbols_shared(monkeypatch):
    stub(monkeypatch, shut={"FX:USDMXN"})
    d = C.build("cross", "1m", 120, "session")
    assert d["live_count"] == 4  # the live count never includes a shut market
    assert len(d["labels"]) == 29 and d["rows"] == 120  # every symbol with data, minus the one with none
    assert pd.Timestamp(d["window"]["to"]) <= pd.Timestamp("2026-12-04 20:59", tz="UTC")  # Friday's session, not today
    m = np.array(d["matrix"])
    assert np.allclose(np.diag(m), 1.0) and np.allclose(m, m.T, equal_nan=True)


def test_idx_preset_is_daily_whatever_window_is_asked(monkeypatch):
    seen = []

    def fake(symbol, tf, at=None):
        seen.append(tf)
        days = pd.date_range(end="2026-12-04", periods=400, freq="B", tz="UTC")
        return C.Bars(pd.Series(prices(abs(hash(symbol)) % 997, 400), days), "Yahoo Finance")

    monkeypatch.setattr(C, "get_bars", fake)
    monkeypatch.setattr(pd.Timestamp, "now", classmethod(lambda cls, tz=None: pd.Timestamp("2026-12-05 13:00", tz="UTC")))
    d = C.build("idx", "5m", 250, "live")
    assert set(seen) == {"1d"} and d["tf"] == "1d" and d["rows"] == 250 and len(d["labels"]) == 14
    assert d["window"]["to"] < "2026-12-05" and d["crit_r"] == pytest.approx(0.1239, abs=1e-3)


def test_a_symbol_with_gappy_bars_is_out_with_a_reason(monkeypatch):
    stub(monkeypatch, shut=set())
    real = C.get_bars

    def gappy(symbol, tf, at=None):
        b = real(symbol, tf, at)
        if symbol == "FX:AUDUSD":  # Yahoo's AUD/USD has about half of its minutes
            b = C.Bars(b.close.iloc[::2], b.source)
        return b

    monkeypatch.setattr(C, "get_bars", gappy)
    d = C.build("cross", "1m", 120, "session")
    aud = next(s for s in d["symbols"] if s["symbol"] == "FX:AUDUSD")
    assert not aud["in_matrix"] and aud["why_out"] == "too few shared bars at this window" and len(d["labels"]) == 29


def test_bot_tool_returns_pairs_and_what_was_left_out(monkeypatch):
    stub(monkeypatch, shut=set())
    d = C.matrix_tool("cross", "1m", 120, "live")
    assert d["live"] == 4 and len(d["most_correlated"]) == 6 and d["most_correlated"][0]["r"] >= d["most_correlated"][-1]["r"]
    assert {x["symbol"] for x in d["left_out"]} >= {"NVDA", "SPY"} and d["left_out"][0]["why"]
    assert C.matrix_tool("cross", "9m")["error"]  # a bad argument is an {error}, not an exception


def test_bad_arguments():
    for kw in ({"preset": "x"}, {"tf": "4h"}, {"n": 77}, {"mode": "x"}):
        with pytest.raises(ValueError):
            C.build(**{"preset": "cross", "tf": "1m", "n": 120, "mode": "live", **kw})


# ── the route ───────────────────────────────────────────────────────────────────────────────────────────────────────────

def test_route_serves_the_matrix_and_caches_it(monkeypatch):
    stub(monkeypatch, shut=set())
    lab_corr._cache.clear()
    app = FastAPI()
    app.include_router(lab_corr.router)
    cl = TestClient(app)
    r = cl.get("/api/lab/corr/matrix", params={"preset": "cross", "tf": "1m", "n": 120})
    assert r.status_code == 200, r.text
    d = r.json()
    assert d["labels"][:3] == ["ADA", "AVAX", "BTC"] and isinstance(d["asof"], int)
    calls = []
    monkeypatch.setattr(C, "build", lambda *a, **k: calls.append(1) or d)
    cl.get("/api/lab/corr/matrix", params={"preset": "cross", "tf": "1m", "n": 120})
    assert calls == []  # the second request is served from the cache
    assert cl.get("/api/lab/corr/matrix", params={"tf": "9m"}).status_code == 422
    assert cl.get("/api/lab/corr/matrix", params={"n": 77}).status_code == 422
    assert cl.get("/api/lab/corr/presets").json()["cross"][0]["symbol"] == "BINANCE:ADAUSDT"


def test_no_inverse_pair_when_every_pair_moves_together():
    # 2026-12-06: with only crypto live every r was positive and the tile showed "+0.84" as the most inverse pair
    import pandas as pd

    from edgewise.quant import corr as C

    m = pd.DataFrame([[1, 0.9, 0.84], [0.9, 1, 0.88], [0.84, 0.88, 1]], index=list("abc"), columns=list("abc"))
    s = C._pair_stats(m, {k: k.upper() for k in "abc"})
    assert s["inverse"] is None and s["strongest"]["r"] == 0.9
    m.loc["a", "c"] = m.loc["c", "a"] = -0.2
    assert C._pair_stats(m, {k: k.upper() for k in "abc"})["inverse"]["r"] == -0.2
