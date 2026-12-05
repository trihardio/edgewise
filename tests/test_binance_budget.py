"""The Binance futures request budget every process shares (data/binance_budget.py). No network."""
import io
import json
import urllib.error
import urllib.request

import ccxt
import pandas as pd
import pytest

from edgewise.data import binance_budget as bb
from edgewise.data import market

K = "https://fapi.binance.com/fapi/v1/klines?symbol=BTCUSDT&limit="


@pytest.fixture
def clock(monkeypatch):
    c = {"t": 600_000.0}  # the start of a minute and of a 5-minute window
    monkeypatch.setattr(bb.time, "time", lambda: c["t"])
    monkeypatch.setattr(bb.time, "sleep", lambda s: c.__setitem__("t", c["t"] + s))
    return c


def _used():
    return json.loads(bb.STATE.read_text())["weight"]["used"]


def test_cost_follows_the_limit_asked_for():
    assert [bb.cost(K + n)[1] for n in ("99", "100", "499", "500", "1000", "1500")] == [1, 2, 2, 5, 5, 10]
    assert bb.cost("https://fapi.binance.com/fapi/v1/ticker/24hr") == ("weight", 40)
    assert bb.cost("https://fapi.binance.com/futures/data/openInterestHist?symbol=X")[0] == "data"


def test_bulk_waits_for_the_next_minute_and_leaves_room_for_the_chart(clock):
    with bb.bulk():
        for _ in range(750):
            bb.reserve(K + "499")
        assert _used() == bb.BULK_CAP and clock["t"] == 600_000
    bb.reserve(K + "1000")  # the chart still gets through in the same minute
    assert clock["t"] == 600_000
    with bb.bulk():
        bb.reserve(K + "499")
    assert clock["t"] >= 600_060 and _used() == 2


def test_the_chart_is_refused_rather_than_sent_over_the_limit(clock):
    bb.observe(K + "99", {"X-MBX-USED-WEIGHT-1M": "2300"})  # requests from outside Edgewise count too
    with pytest.raises(bb.Busy):
        bb.reserve(K + "99")


def test_after_a_429_nothing_is_sent_until_retry_after(clock, monkeypatch):
    sent = []

    def refuse(req, timeout):
        sent.append(req.full_url)
        raise urllib.error.HTTPError(req.full_url, 429, "Too Many Requests", {"Retry-After": "300"}, io.BytesIO())
    monkeypatch.setattr(urllib.request, "urlopen", refuse)
    for _ in range(3):
        with pytest.raises(bb.Busy, match="about 5 minutes"):
            bb.urlopen(urllib.request.Request(K + "99"), timeout=1)
    with bb.bulk(), pytest.raises(bb.Busy):  # a long pause is never waited out
        bb.reserve(K + "99")
    assert len(sent) == 1
    clock["t"] += 301
    bb.reserve(K + "99")


def test_ccxt_futures_requests_share_the_pause_and_hide_the_raw_error(clock):
    class Ex:
        last_response_headers = None
        calls = 0

        def fetch(self, url, method="GET", headers=None, body=None):
            self.calls += 1
            raise ccxt.RateLimitExceeded("binance 429 limit of IP(203.0.113.9)")
    ex = Ex()
    bb.guard(ex)
    for _ in range(2):
        with pytest.raises(bb.Busy) as e:
            ex.fetch(K + "99")
        assert "203.0.113.9" not in str(e.value)
    assert ex.calls == 1


def test_binance_candles_ask_only_for_the_bars_needed(monkeypatch):
    asked = []
    now = pd.Timestamp("2026-11-29T05:00:00Z").timestamp()

    class Ex:
        timeframes = None

        def parse_timeframe(self, tf):
            return 60

        def fetch_ohlcv(self, pair, timeframe, since, limit):
            asked.append(limit)
            first = -(-since // 60_000) * 60_000
            return [[t, 1.0, 1.0, 1.0, 1.0, 1.0] for t in range(first, int(now * 1000) + 1, 60_000)][:limit]
    monkeypatch.setattr(market, "ccxt_client", lambda venue: Ex())
    monkeypatch.setattr(market, "ccxt_symbol", lambda ex, t: t)
    monkeypatch.setattr(market.time, "time", lambda: now)
    assert len(market._ccxt("binance", "X", "1m", "2026-11-29T04:00:00", None)) == 61
    assert asked == [62]  # one request of weight 1, not 1,000 bars and a second empty one
    asked.clear()
    assert len(market._ccxt("binance", "X", "1m", "2026-11-28T00:00:00", None)) == 29 * 60 + 1
    assert asked == [1000, 742]  # pages still join up
