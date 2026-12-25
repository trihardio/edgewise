import time
from types import SimpleNamespace

import pandas as pd
import pytest
from fastapi.testclient import TestClient

import lemma.api.app as api
from lemma import screener
from lemma.screener import crypto, stocks

STEP = crypto.STEP_MS


def bars(closes, start=0.0, trades=10.0, vol=100.0):
    return [[start + i * STEP, c, c * 1.01, c * 0.99, c, vol, trades] for i, c in enumerate(closes)]


def test_crypto_row_changes_volume_and_spark():
    closes = [100.0] * 276 + [100.0 + i for i in range(1, 14)]  # 289 candles; the last 13 climb
    t = {"last": 113.0, "chg_1d": 5.0, "vol_1d": 2400.0 * 24, "oi": None, "funding_h": 0.001}
    r = crypto.row("XUSDT", t, bars(closes), (1e6, 4.0))
    assert r["chg_5m"] == pytest.approx(100 * (113 / 112 - 1))
    assert r["chg_1h"] == pytest.approx(100 * (113 / 101 - 1))  # the close 12 candles before the last
    assert r["vol_1h"] == 1200.0 and r["rvol_1h"] == pytest.approx(0.5)
    assert r["trd_15m"] == 30.0 and r["oi"] == 1e6 and r["oi_chg_1h"] == 4.0
    assert len(r["spark"]) == crypto.SPARK + 1 and r["spark"][-1] == 113.0


def test_crypto_row_without_trade_counts_or_history():
    t = {"last": 1.0, "chg_1d": None, "vol_1d": None, "oi": 5.0, "funding_h": None}
    r = crypto.row("YUSDT", t, [[0.0, 1, 1, 1, 1, 1, None]] * 3, (None, None))
    assert r["trd_15m"] is None and r["chg_1h"] is None and r["oi"] == 5.0  # Bybit: no trade count, ticker OI
    assert crypto.row("ZUSDT", {**t, "last": None}, [], (None, None)) is None


def test_book_fetches_only_missing_candles(monkeypatch):
    asked = []

    class Fake:
        source = "fake"

        def perps(self):
            return ["AUSDT"]

        def tickers(self):
            return {"AUSDT": {"last": 1.0, "chg_1d": 0.0, "vol_1d": 24.0, "oi": None, "funding_h": 0.0}}

        def candles(self, sym, n):
            asked.append(n)
            now = time.time() * 1000 // STEP * STEP
            return bars([1.0] * n, start=now - (n - 1) * STEP)

        def open_interest(self, sym):
            return 10.0, 1.0

    b = crypto.Book(Fake())
    b.build()
    b.build()
    assert asked[0] == crypto.BARS and asked[1] <= 3 and len(b.bars["AUSDT"]) == crypto.BARS


@pytest.mark.parametrize(("clock", "asks"), [("00:05", 0), ("04:14", 0), ("04:16", 1), ("23:59", 1)])
def test_open_interest_waits_while_the_coin_accounts_trade(monkeypatch, clock, asks):
    """25 December 2026: 515 requests at 00:20 UTC left too few for Flow v2 and Flow Machine, which traded 20 minutes late."""
    asked = []
    api = SimpleNamespace(source="fake", perps=lambda: ["AUSDT"], candles=lambda sym, n: [], open_interest=lambda sym: asked.append(sym) or (1.0, 0.0),
                          tickers=lambda: {"AUSDT": {"last": 1.0, "chg_1d": 0.0, "vol_1d": 1.0, "oi": None, "funding_h": 0.0}})
    monkeypatch.setattr(crypto.time, "time", lambda: pd.Timestamp(f"2026-12-25 {clock}", tz="UTC").timestamp())
    crypto.Book(api).build()
    assert len(asked) == asks


def test_stock_row():
    idx = pd.date_range("2025-01-01", periods=40, freq="1D")
    c = pd.Series([100.0] * 39 + [110.0], index=idx)
    df = pd.DataFrame({"Open": c.shift(1).fillna(100.0) * 1.02, "High": c + 1, "Low": c - 1, "Close": c,
                       "Volume": [1000.0] * 39 + [3000.0]})
    r = stocks.row("idx", "BBCA", "Bank Central Asia", df)
    assert r["symbol"] == "IDX:BBCA" and r["chg_1d"] == pytest.approx(10.0) and r["gap"] == pytest.approx(2.0)
    assert r["rvol"] == pytest.approx(3.0) and r["lots"] == 30.0 and len(r["spark"]) == 30


def test_lazy_serves_stale_then_refreshes(tmp_path, monkeypatch):
    monkeypatch.setattr(screener, "CACHE", tmp_path)
    n = {"calls": 0}

    def build():
        n["calls"] += 1
        return {"rows": [n["calls"]]}

    lz = screener.Lazy(build, ttl=0.0, name="t")
    assert lz.get()["rows"] == [1]
    assert lz.get()["rows"] in ([1], [2])  # stale copy at once, rebuild in the background
    time.sleep(0.1)
    again = screener.Lazy(build, ttl=60.0, name="t")  # a restart opens on the disk copy, marked stale
    assert again.get()["stale"] is True


def test_route_validates_and_adds_filters(monkeypatch):
    monkeypatch.setattr(stocks, "table", lambda m: {"rows": [], "universe": 0})
    c = TestClient(api.app)
    r = c.get("/api/screener", params={"group": "idx"})
    assert r.status_code == 200 and r.json()["group"] == "idx"
    assert {f["id"] for f in r.json()["quick_filters"]} >= {"high-volume", "big-movers", "vlt"}
    assert c.get("/api/screener", params={"group": "fx"}).status_code == 422
    assert c.get("/api/screener", params={"group": "crypto", "venue": "okx"}).status_code == 422


def test_stock_row_flags_a_session_yahoo_sent_without_prices():
    idx = pd.date_range("2025-01-01", periods=30, freq="1D")
    c = pd.Series([100.0] * 29 + [float("nan")], index=idx)
    df = pd.DataFrame({"Open": c, "High": c, "Low": c, "Close": c, "Volume": 1000.0})
    r = stocks.row("idx", "BBCA", "", df)
    assert r["t"] == idx[-2] and r["pending"] == idx[-1] and r["last"] == 100.0  # last real close, gap flagged


# ── live layer and fallbacks (2026-11-25: "make it pull data realtime, and get alternatives not just from Yahoo") ──
def _daily(closes, last_day="2026-11-24", nan_last=False):
    idx = pd.bdate_range(end=last_day, periods=len(closes))
    df = pd.DataFrame({"Open": closes, "High": closes, "Low": closes, "Close": closes, "Volume": 1e6}, index=idx)
    if nan_last:  # Yahoo sent the newest session with volume but no prices
        df.loc[df.index[-1], ["Open", "High", "Low", "Close"]] = float("nan")
    return df


def _minutes(day, prices):
    t = pd.date_range(f"{day} 09:00", periods=len(prices), freq="min", tz="Asia/Jakarta")
    return pd.DataFrame({"Open": prices, "High": [p + 5 for p in prices], "Low": [p - 5 for p in prices],
                         "Close": prices, "Volume": 1000.0}, index=t)


def test_session_bar_and_with_bar_build_todays_row():
    two = pd.concat([_minutes("2026-11-24", [5700, 5750]), _minutes("2026-11-25", [5800, 5900, 5850])])
    bar = stocks.session_bar(two, "Asia/Jakarta")
    assert (bar["date"], bar["open"], bar["high"], bar["low"], bar["close"], bar["volume"]) == \
        (pd.Timestamp("2026-11-25"), 5800, 5905, 5795, 5850, 3000)       # only the last session, aggregated
    daily = _daily([5600.0] * 25, "2026-11-24")
    out = stocks.with_bar(daily, bar)
    assert out.index[-1] == pd.Timestamp("2026-11-25") and out["close"].iloc[-1] == 5850 and len(out) == 26
    same = stocks.with_bar(_daily([5600.0] * 25, "2026-11-25", nan_last=True), bar)
    assert len(same) == 25 and same["close"].iloc[-1] == 5850             # an empty newest row is replaced
    assert stocks.session_bar(pd.DataFrame(), "Asia/Jakarta") is None     # Yahoo sent nothing


def test_build_takes_the_live_session_and_fills_lagging_closes(monkeypatch):
    monkeypatch.setattr(stocks, "universe", lambda m: [{"ticker": "BBCA", "name": "BCA"}, {"ticker": "BBRI", "name": "BRI"}])
    stocks._daily.clear()
    daily = pd.concat({"BBCA.JK": _daily([5600.0] * 25), "BBRI.JK": _daily([4000.0] * 25, nan_last=True)}, axis=1)
    live = pd.concat({"BBCA.JK": _minutes("2026-11-24", [5700, 5800])}, axis=1)      # BBRI has no 1-minute bars
    monkeypatch.setattr(stocks, "fetch", lambda syms: daily)
    monkeypatch.setattr(stocks, "fetch_live", lambda syms: live)
    monkeypatch.setattr(stocks, "official_day", lambda day: {"BBRI": {"OpenPrice": 4000, "High": 4100, "Low": 3990, "Close": 4080, "Volume": 5e6}})
    t = stocks.build("idx")
    rows = {r["ticker"]: r for r in t["rows"]}
    assert rows["BBCA"]["last"] == 5800 and t["live_at"] is not None            # Yahoo 1-minute layer
    assert rows["BBRI"]["last"] == 4080 and rows["BBRI"]["pending"] is None and t["behind"] == []  # exchange close
    assert "1-minute" in t["source"] and "exchange's daily summary" in t["source"]


def test_build_falls_back_to_official_bars_when_yahoo_sends_nothing(monkeypatch):
    monkeypatch.setattr(stocks, "universe", lambda m: [{"ticker": "BBCA", "name": "BCA"}])
    stocks._daily.clear()
    monkeypatch.setattr(stocks, "fetch", lambda syms: pd.DataFrame())
    monkeypatch.setattr(stocks, "fetch_live", lambda syms: pd.DataFrame())
    official = _daily([5675.0] * 24 + [5800.0]).rename(columns=str.lower)
    monkeypatch.setattr(stocks, "official_history", lambda tickers, sessions=260: {"BBCA": official})
    t = stocks.build("idx")
    assert t["rows"][0]["last"] == 5800 and round(t["rows"][0]["chg_1d"], 2) == 2.2
    assert "exchange's own summaries" in t["source"]
    stocks._daily.clear()
