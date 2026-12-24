"""LSE Data source and live relay (data/lse.py, api/live.py). No test reaches LSE's servers: the key is blanked and
every client is a fake."""
import asyncio
import json
import logging
import subprocess
import sys
import time

import pandas as pd
import pytest
from fastapi import FastAPI
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.testclient import TestClient
from lse import Tick
from starlette.testclient import WebSocketDenialResponse
from starlette.websockets import WebSocketDisconnect

import lemma.api.app as api
from lemma.api import live
from lemma.data import lse

KEY = "test-key-not-real"


@pytest.fixture(autouse=True)
def _no_key(monkeypatch, tmp_path):
    """No key, no shared cache, and the runtime symbol table in a temp folder, whatever .env says on this machine."""
    monkeypatch.setattr(lse, "_key", lambda: None)
    monkeypatch.setattr(lse, "SYMBOLS_FILE", tmp_path / "lse-symbols.json")
    monkeypatch.setattr(lse, "CALLS_FILE", tmp_path / "lse-calls.json")
    lse._cache.clear()
    yield
    lse._cache.clear()


def _with_key(monkeypatch, fake):
    monkeypatch.setattr(lse, "_key", lambda: KEY)
    monkeypatch.setattr(lse, "client", lambda: fake)


# ── symbols ──────────────────────────────────────────────────────
@pytest.mark.parametrize("tv, want", [
    ("NASDAQ:AAPL", ("us_stocks", "AAPL")),
    ("NYSE:BRK.B", ("us_stocks", "BRK.B")),
    ("AMEX:SPY", ("us_stocks", "SPY")),
    ("FX:EURUSD", ("forex", "EUR_USD")),
    ("OANDA:gbpjpy", ("forex", "GBP_JPY")),
    ("BINANCE:BTCUSDT", ("crypto", "BTCUSDT")),
    ("BINANCE:BTCUSDT.P", None),  # perpetuals are not LSE's spot pairs
    ("IDX:BBRI", None),  # LSE has no IDX
    ("BYBIT:BTCUSDT", None),  # another venue's price is not Binance's
    ("SYNTH:demo", None),
    ("FX:DXY", None),
    ("COMEX:GC1!", None),  # futures need a key to look up
    ("TVC:DXY", None),
    ("AAPL", None),
])
def test_to_lse_mapping(tv, want):
    assert lse.to_lse(tv) == want


def test_stream_names():
    assert lse.stream_name("FX:EURUSD") == "EUR/USD"
    assert lse.stream_name("NASDAQ:AAPL") == "AAPL"
    assert lse.stream_name("BINANCE:BTCUSDT") is None  # the browser streams Binance itself
    assert lse.stream_name("IDX:BBRI") is None


class FakePairs:
    def __init__(self, rows):
        self.rows, self.calls = rows, []

    def pair_page(self, market, q=None, limit=0):
        self.calls.append((market, q))
        return {"pairs": self.rows.get(market, [])}


def test_futures_resolve_at_runtime_and_are_kept(monkeypatch):
    fake = FakePairs({"futures": [{"symbol": "GCZ6"}, {"symbol": "GC1!"}], "indices": [{"symbol": "DXY"}]})
    _with_key(monkeypatch, fake)
    assert lse.to_lse("COMEX:GC1!") == ("futures", "GC1!")  # the continuous contract, not a dated one
    assert lse.to_lse("TVC:DXY") == ("indices", "DXY")
    lse._cache.clear()
    assert lse.to_lse("COMEX:GC1!") == ("futures", "GC1!")
    assert fake.calls == [("futures", "GC"), ("indices", "DXY")]  # the second answer came from the saved table
    saved = json.loads(lse.SYMBOLS_FILE.read_text())
    assert saved["COMEX:GC1!"]["market"] == "futures"


def test_a_future_lse_does_not_list_is_none_and_not_asked_again_today(monkeypatch):
    fake = FakePairs({"futures": [{"symbol": "GCZ6"}]})
    _with_key(monkeypatch, fake)
    assert lse.to_lse("COMEX:GC1!") is None
    lse._cache.clear()
    assert lse.to_lse("COMEX:GC1!") is None
    assert len(fake.calls) == 1


# ── limits ───────────────────────────────────────────────────────
def test_sixty_calls_a_minute_then_refused(monkeypatch):
    for _ in range(lse.CALLS_PER_MINUTE):
        lse._take_call()
    with pytest.raises(lse.LSEError) as e:
        lse._take_call()
    assert e.value.code == "local-limit"
    lse.CALLS_FILE.write_text(json.dumps([time.time() - 61] * lse.CALLS_PER_MINUTE))  # a minute ago
    lse._take_call()  # the old ones no longer count
    for broken in ("[1.0, 2", json.dumps([time.time() + 9_999] * lse.CALLS_PER_MINUTE)):  # cut off, or a clock set back
        lse.CALLS_FILE.write_text(broken)
        lse._take_call()


def _process(code):
    head = f"import time\nfrom pathlib import Path\nfrom lemma.data import lse\nlse.CALLS_FILE = Path({str(lse.CALLS_FILE)!r})\n"
    return subprocess.Popen([sys.executable, "-c", head + code], stdout=subprocess.PIPE, text=True)


def test_two_processes_share_the_sixty_calls_and_a_killed_one_leaves_no_lock():
    take = ("n = 0\nfor _ in range(40):\n    try:\n        lse._take_call()\n        n += 1\n"
            "    except lse.LSEError:\n        pass\nprint(n)")
    assert sum(int(p.communicate(timeout=30)[0]) for p in [_process(take), _process(take)]) == lse.CALLS_PER_MINUTE

    lse.CALLS_FILE.unlink()
    holder = _process("f = open(lse.CALLS_FILE, 'a+')\nlse.fcntl.flock(f, lse.fcntl.LOCK_EX)\nprint('held', flush=True)\ntime.sleep(60)")
    assert holder.stdout.readline().strip() == "held"
    holder.kill()
    holder.wait(10)
    t = time.monotonic()
    lse._take_call()
    assert time.monotonic() - t < 5


def test_every_http_call_of_the_client_is_counted_and_its_timeout_capped(monkeypatch):
    seen = []
    monkeypatch.setattr(lse._pkg.LSE, "_open", lambda self, url, headers=None, timeout=None: seen.append(timeout))
    c = lse._make(KEY)
    c._open("https://download.londonstrategicedge.com/v3/health", timeout=600)
    assert seen == [lse.HTTP_TIMEOUT] and len(json.loads(lse.CALLS_FILE.read_text())) == 1
    assert c.wait_for_limit is False and c.retries == 1


# ── bars ─────────────────────────────────────────────────────────
def _yahoo_like():
    idx = pd.DatetimeIndex(["2026-12-03", "2026-12-04"], tz="UTC", name="time")
    return pd.DataFrame({"open": [1.0, 2], "high": [2.0, 3], "low": [0.5, 1], "close": [1.5, 2.5],
                         "volume": [10.0, 20]}, index=idx)


def test_bars_without_a_key_read_load_ohlcv_and_never_build_a_client(monkeypatch):
    monkeypatch.setattr(lse, "client", lambda: pytest.fail("no client without a key"))
    monkeypatch.setattr(lse, "load_ohlcv", lambda *a, **k: _yahoo_like())
    df, src = lse.bars("NASDAQ:AAPL", "1d")
    assert src == "Yahoo Finance" and len(df) == 2


class FakeCandles:
    def __init__(self, rows=None, error=None):
        self.rows, self.error, self.asked = rows, error, []

    def candles(self, sym, tf, start=None, end=None, limit=0, market=None):
        self.asked.append((sym, tf, market, limit))
        if self.error:
            raise self.error
        return [dict(r) for r in self.rows]


def test_bars_fall_back_when_lse_refuses_and_log_no_key(monkeypatch, caplog):
    _with_key(monkeypatch, FakeCandles(error=lse.LSEError(503, f"down (key {KEY})", "upstream")))
    monkeypatch.setattr(lse, "load_ohlcv", lambda *a, **k: _yahoo_like())
    with caplog.at_level(logging.WARNING, logger=lse.__name__):
        df, src = lse.bars("NASDAQ:AAPL", "1d", limit=1)
    assert src == "Yahoo Finance" and len(df) == 1
    assert "down" in caplog.text and KEY not in caplog.text


def test_bars_from_lse_have_load_ohlcv_shape(monkeypatch):
    # rows as LSE's candles() gives them: daily candles stamped at their first traded minute, with the session `date`
    rows = [{"timestamp": "2026-12-03T09:02:00Z", "date": "2026-12-03", "symbol": "AAPL", "open": 1, "high": 2,
             "low": 0.5, "close": 1.5, "volume": 100, "trades": 7},
            {"timestamp": "2026-12-04T09:01:00Z", "date": "2026-12-04", "symbol": "AAPL", "open": 2, "high": 3,
             "low": 1, "close": 2.5, "volume": None, "trades": 9}]
    fake = FakeCandles(rows)
    _with_key(monkeypatch, fake)
    df, src = lse.bars("NASDAQ:AAPL", "1d", limit=2)
    assert src == "LSE Data"
    assert fake.asked == [("AAPL", "1d", "us_stocks", 2)]
    want = _yahoo_like()
    assert list(df.columns) == list(want.columns) and df.index.name == "time" and str(df.index.tz) == "UTC"
    assert list(df.index) == list(want.index)  # 00:00 UTC of the session date, as Yahoo's daily bars
    assert df["volume"].tolist() == [100.0, 0.0] and df.attrs["symbol"] == "NASDAQ:AAPL"


def test_bars_skip_lse_for_idx_and_timeframes_it_lacks(monkeypatch):
    _with_key(monkeypatch, FakeCandles(error=AssertionError("LSE asked")))
    monkeypatch.setattr(lse, "load_ohlcv", lambda *a, **k: _yahoo_like())
    assert lse.bars("IDX:BBRI", "1d")[1] == "Yahoo Finance"
    assert lse.bars("NASDAQ:AAPL", "2h")[1] == "Yahoo Finance"
    assert lse.bars("BINANCE:ETHUSDT.P", "1h")[1] == "Binance"


def test_bars_skip_lse_for_intraday_reads_that_reach_today(monkeypatch):
    # LSE stores a trading day only after it ends: a 1m read up to now came back ending at the last stored day, a day
    # and a half old, and was taken as current (the live correlation matrix showed 26 of 30 symbols stale, D-170)
    _with_key(monkeypatch, FakeCandles(error=AssertionError("LSE asked")))
    monkeypatch.setattr(lse, "load_ohlcv", lambda *a, **k: _yahoo_like())
    today = pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d")
    assert lse.bars("BINANCE:BTCUSDT", "1m", start="2026-12-03T00:00:00")[1] == "Binance"
    assert lse.bars("NASDAQ:AAPL", "15s", start=today, end=f"{today}T20:00:00")[1] == "Yahoo Finance"
    rows = [{"timestamp": "2026-12-03T15:00:00Z", "open": 1, "high": 2, "low": 0.5, "close": 1.5, "volume": 10}]
    _with_key(monkeypatch, FakeCandles(rows))
    assert lse.bars("NASDAQ:AAPL", "1m", start="2026-12-03", end="2026-12-04")[1] == "LSE Data"  # a past session
    assert lse.bars("NASDAQ:AAPL", "1d", limit=1)[1] == "LSE Data"  # closed sessions only, as a daily read wants


# ── tools ────────────────────────────────────────────────────────
TOOL_CALLS = [
    lambda: lse.lse_candles("NASDAQ:AAPL"),
    lambda: lse.lse_options_chain("AAPL"),
    lambda: lse.lse_options_flow("NASDAQ:AAPL"),
    lambda: lse.lse_series("US10Y"),
    lambda: lse.lse_economic_calendar("US"),
]


@pytest.mark.parametrize("call", TOOL_CALLS)
def test_tools_without_a_key_answer_an_error(call):
    out = call()
    assert set(out) == {"error"} and "LSE_API_KEY not set" in out["error"]


class Broken:
    def __getattr__(self, name):
        def fail(*a, **k):
            raise lse.LSEError(403, "plan-required", "plan-required")
        return fail


@pytest.mark.parametrize("call", TOOL_CALLS)
def test_tools_never_raise(monkeypatch, call):
    _with_key(monkeypatch, Broken())
    assert "error" in call()


def test_options_flow_can_ask_for_a_past_session(monkeypatch):
    # the tape is today's by default, so on a Saturday it was empty and the tool had no way to ask for Friday (D-170)
    asked = {}

    class Tape:
        def options_flow(self, u, **kw):
            asked.update(kw, u=u)
            return [{"premium": 60.0}]

    _with_key(monkeypatch, Tape())
    out = lse.lse_options_flow("NASDAQ:NVDA", start="2026-12-04", end="2026-12-04")
    assert out["rows"] == [{"premium": 60.0}] and asked["u"] == "NVDA"
    assert asked["start"] == "2026-12-04" and asked["end"] == "2026-12-04"


def test_calendar_without_dates_reads_from_today(monkeypatch):
    # LSE sorts the calendar oldest first: an open window came back as December 2016 events (D-170)
    asked = {}

    class Cal:
        def economic_calendar(self, region, **kw):
            asked.update(kw)
            return []

    _with_key(monkeypatch, Cal())
    lse.lse_economic_calendar("US")
    assert asked["start"] == pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d") and asked["end"] is None
    lse.lse_economic_calendar("US", start="2026-11-01", end="2026-11-30")
    assert asked["start"] == "2026-11-01"


def test_options_chain_raises_without_a_key():
    with pytest.raises(lse.LseUnavailable):
        lse.options_chain("AAPL")


def test_cli_prints_json(capsys):
    assert lse.main(["series", "symbol=US10Y"]) == 0
    assert "LSE_API_KEY not set" in json.loads(capsys.readouterr().out)["error"]
    assert lse.main(["nope"]) == 2


# ── websocket: origin and the no-key answer ──────────────────────
def _tiny():
    app = FastAPI()
    app.include_router(live.router)
    return TestClient(app)


def _like_app_py():
    """app.py's own middleware stack (the same TrustedHost hosts and the same http Origin function) around the router."""
    app = FastAPI()
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=sorted(api.LOCAL_HOSTS))
    app.middleware("http")(api._local_origin_only)
    app.include_router(live.router)
    return TestClient(app)


def test_live_mirrors_app_py():
    assert live.LOCAL_HOSTS == api.LOCAL_HOSTS
    assert live.SYMBOL_RE.pattern == api.SYMBOL_RE.pattern


@pytest.mark.parametrize("make", [_tiny, _like_app_py])
@pytest.mark.parametrize("origin", ["https://evil.example", "http://127.0.0.1.evil.example", "null"])
def test_foreign_origin_is_refused_with_1008(make, origin):
    with pytest.raises(WebSocketDisconnect) as e, make().websocket_connect("/api/live/ws", headers={"origin": origin}):
        pass
    assert e.value.code == 1008


@pytest.mark.parametrize("make", [_tiny, _like_app_py])
@pytest.mark.parametrize("headers", [{"origin": "http://localhost:5173"}, {"origin": "http://127.0.0.1:47615"}, {}])
def test_local_or_missing_origin_without_a_key_gets_off_and_a_clean_close(make, headers):
    with make().websocket_connect("/api/live/ws", headers=headers) as ws:
        assert ws.receive_json() == {"status": "off", "reason": "LSE_API_KEY not set"}
        with pytest.raises(WebSocketDisconnect) as e:
            ws.receive_json()
    assert e.value.code == 1000


def test_trusted_host_covers_the_websocket_scope():
    with pytest.raises(WebSocketDenialResponse) as e, _like_app_py().websocket_connect(
            "/api/live/ws", headers={"host": "rebound.evil.example", "origin": "http://localhost:5173"}):
        pass
    assert e.value.status_code == 400


def test_status_without_a_key():
    assert _tiny().get("/api/live/status").json() == {"lse": False, "reason": "LSE_API_KEY not set",
                                                      "connected": False, "symbols": 0}


# ── the hub: ref counts, throttle, the shared socket ─────────────
class FakeUp:
    def __init__(self, tick_on_add=False):
        self.emit, self.connected, self.reason = None, False, ""
        self.added, self.removed, self.tick_on_add = [], [], tick_on_add

    async def add(self, symbols):
        self.added.append(list(symbols))
        if self.tick_on_add:
            loop = asyncio.get_running_loop()
            for s in symbols:
                loop.call_soon(self.emit, s, {"symbol": s, "price": 101.5, "bid": None, "ask": None,
                                              "volume": None, "t": 1764882000000})
        return [s for s in symbols if s.startswith("IDX:")]

    def remove(self, symbols):
        self.removed.append(list(symbols))


def test_subscriptions_are_ref_counted_across_tabs():
    async def run():
        up = FakeUp()
        hub, a, b = live.Hub(up), asyncio.Queue(), asyncio.Queue()
        hub.join(a)
        hub.join(b)
        assert await hub.subscribe(a, ["NASDAQ:AAPL", "IDX:BBRI"]) == ["IDX:BBRI"]
        assert await hub.subscribe(b, ["NASDAQ:AAPL", "NASDAQ:AAPL"]) == []
        assert up.added == [["NASDAQ:AAPL", "IDX:BBRI"]] and hub.refs == {"NASDAQ:AAPL": 2}
        hub.tick("NASDAQ:AAPL", {"price": 1})
        assert a.get_nowait() == b.get_nowait() == {"price": 1}
        await hub.leave(a)
        assert up.removed == [] and hub.refs == {"NASDAQ:AAPL": 1}
        await hub.unsubscribe(b, ["NASDAQ:AAPL"])
        assert up.removed == [["NASDAQ:AAPL"]] and hub.refs == {}
        hub.tick("NASDAQ:AAPL", {"price": 2})
        assert b.empty()
    asyncio.run(run())


def test_a_symbol_stays_on_the_stream_when_its_last_tab_leaves_while_another_is_subscribing():
    async def run():
        up, looking = FakeUp(), asyncio.Event()
        hub, a, b = live.Hub(up), asyncio.Queue(), asyncio.Queue()
        hub.join(a)
        hub.join(b)
        await hub.subscribe(a, ["NASDAQ:AAPL"])

        async def slow_add(symbols):
            await looking.wait()
            return []
        up.add = slow_add
        joining = asyncio.create_task(hub.subscribe(b, ["NASDAQ:AAPL", "COMEX:GC1!"]))
        await asyncio.sleep(0)
        await hub.leave(a)
        looking.set()
        assert await joining == [] and up.removed == [] and hub.refs == {"NASDAQ:AAPL": 1, "COMEX:GC1!": 1}
        await hub.leave(b)
        assert sorted(up.removed[0]) == ["COMEX:GC1!", "NASDAQ:AAPL"]
    asyncio.run(run())


def test_a_tab_past_fifty_symbols_gets_the_rest_back():
    async def run():
        hub, q = live.Hub(FakeUp()), asyncio.Queue()
        hub.join(q)
        bad = await hub.subscribe(q, [f"NASDAQ:S{i}" for i in range(52)])
        assert bad == ["NASDAQ:S50", "NASDAQ:S51"] and len(hub.refs) == 50
    asyncio.run(run())


def test_at_most_four_ticks_a_second_and_the_newest_wins():
    async def run():
        now = [100.0]
        hub, q = live.Hub(FakeUp()), asyncio.Queue()
        hub.clock = lambda: now[0]
        hub.join(q)
        await hub.subscribe(q, ["FX:EURUSD"])
        hub.tick("FX:EURUSD", {"price": 1})
        now[0] = 100.1
        for p in (2, 3, 4):
            hub.tick("FX:EURUSD", {"price": p})
        assert q.qsize() == 1
        await asyncio.sleep(0.3)  # the held tick goes out in its slot, 0.25 s after the first
        assert [q.get_nowait()["price"] for _ in range(q.qsize())] == [1, 4]
    asyncio.run(run())


def test_websocket_relays_ticks_and_unavailable_symbols(monkeypatch):
    up = FakeUp(tick_on_add=True)
    monkeypatch.setattr(live, "HUB", live.Hub(up))
    monkeypatch.setattr(lse, "_key", lambda: KEY)
    with _like_app_py().websocket_connect("/api/live/ws", headers={"origin": "http://localhost:5173"}) as ws:
        assert ws.receive_json() == {"status": "on", "connected": False}
        ws.send_text("not json")
        ws.send_json({"subscribe": ["NASDAQ:AAPL", "IDX:BBRI", "../etc/passwd", 7]})
        assert ws.receive_json() == {"unavailable": ["IDX:BBRI"]}
        assert ws.receive_json() == {"symbol": "NASDAQ:AAPL", "price": 101.5, "bid": None, "ask": None,
                                     "volume": None, "t": 1764882000000}
        assert _like_app_py().get("/api/live/status").json()["symbols"] == 1
    assert up.added == [["NASDAQ:AAPL", "IDX:BBRI"]]
    assert up.removed == [["NASDAQ:AAPL"]] and live.HUB.refs == {}  # the closed tab gave its symbol back


class FakeStream:
    """lse.LSE's streaming surface as LseUpstream uses it."""

    def __init__(self, ticks):
        self.ticks, self.cb, self.subs, self.disconnected = ticks, {}, set(), False

    def on(self, event, f):
        self.cb[event] = f

    def subscribe(self, syms):
        self.subs |= set(syms)

    def unsubscribe(self, syms):
        self.subs -= set(syms)

    @property
    def subscriptions(self):
        return set(self.subs)

    def disconnect(self):
        self.disconnected = True

    async def stream_async(self, symbols, reconnect=True):
        assert symbols == [] and reconnect is False
        self.cb["authenticated"]()
        for t in self.ticks:
            yield t


def test_upstream_maps_any_spelling_back_to_the_tv_symbols(monkeypatch):
    fake = FakeStream([Tick("EUR_USD", 1.1, timestamp="2026-12-04T21:00:00Z"), Tick("aapl", 200.0, 199.9, 200.1, 5),
                       Tick("MSFT", 1.0)])
    monkeypatch.setattr(lse, "stream_client", lambda: fake)
    got = []

    async def run():
        up = live.LseUpstream()
        up.emit = lambda s, m: got.append((s, m))
        assert await up.add(["FX:EURUSD", "OANDA:EURUSD", "NASDAQ:AAPL", "IDX:BBRI"]) == ["IDX:BBRI"]
        await asyncio.sleep(0.05)
        assert fake.subs == {"EUR/USD", "AAPL"}  # asked once each, before the socket authenticated
        up.authed = True  # as while a session is up
        up.remove(["FX:EURUSD"])
        assert fake.subs == {"EUR/USD", "AAPL"}  # OANDA:EURUSD still wants EUR/USD
        up.remove(["OANDA:EURUSD"])
        assert fake.subs == {"AAPL"} and not fake.disconnected
        up.remove(["NASDAQ:AAPL"])
        assert fake.disconnected  # nobody watches: the socket closes
        up.task.cancel()
    asyncio.run(run())
    assert sorted((s, m["price"]) for s, m in got) == [("FX:EURUSD", 1.1), ("NASDAQ:AAPL", 200.0),
                                                        ("OANDA:EURUSD", 1.1)]
    by = dict(got)
    assert by["FX:EURUSD"]["t"] == 1796418000000 and by["NASDAQ:AAPL"]["bid"] == 199.9
