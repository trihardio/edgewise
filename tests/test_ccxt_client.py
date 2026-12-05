"""ccxt_client loads a venue's market list once, however many threads ask for it cold.

Measured 2026-12-04: after an API restart, 8 paper-fill threads each built their own Binance client; the 8 market-list
loads fought for the GIL and took 6.8-15.2 s instead of 1.3 s, so /api/paper took 15-27 s."""

import sys
import threading
import time
import types
from concurrent.futures import ThreadPoolExecutor

from edgewise.data import market


def test_cold_clients_load_the_market_list_once(monkeypatch):
    loads = []

    class Venue:
        def __init__(self, cfg):
            self.cfg = cfg

        def load_markets(self):
            loads.append(threading.get_ident())
            time.sleep(0.2)  # long enough that every thread arrives while the first is still loading

    monkeypatch.setitem(sys.modules, "ccxt", types.SimpleNamespace(bybit=Venue))
    monkeypatch.setattr(market, "_clients", {})
    with ThreadPoolExecutor(8) as ex:
        got = list(ex.map(lambda _: market.ccxt_client("bybit"), range(8)))
    assert len(loads) == 1
    assert all(c is got[0] for c in got)


def test_a_failed_load_is_not_kept(monkeypatch):
    calls = []

    class Venue:
        def __init__(self, cfg):
            pass

        def load_markets(self):
            calls.append(1)
            if len(calls) == 1:
                raise ConnectionError("venue down")

    monkeypatch.setitem(sys.modules, "ccxt", types.SimpleNamespace(bybit=Venue))
    monkeypatch.setattr(market, "_clients", {})
    try:
        market.ccxt_client("bybit")
    except ConnectionError:
        pass
    assert market.ccxt_client("bybit") is not None  # the next caller tries again
    assert len(calls) == 2


def test_callers_queued_behind_a_failed_load_get_its_error_instead_of_retrying_one_by_one(monkeypatch):
    """2026-12-05: Binance's market list timed out (10 s connects); 8 paper-fill threads and the crypto brief each
    retried the load in turn behind the venue lock, so /api/paper and an API reload hung for over 7 minutes."""
    calls = []

    class Venue:
        def __init__(self, cfg):
            pass

        def load_markets(self):
            calls.append(1)
            time.sleep(0.2)  # every other thread queues behind this load
            raise ConnectionError("connect timeout")

    monkeypatch.setitem(sys.modules, "ccxt", types.SimpleNamespace(bybit=Venue))
    monkeypatch.setattr(market, "_clients", {})
    monkeypatch.setattr(market, "_building", {})
    monkeypatch.setattr(market, "_failed", {})

    def ask(_):
        try:
            market.ccxt_client("bybit")
        except Exception as e:  # noqa: BLE001 - the test counts what each caller got
            return e
        return None

    t0 = time.monotonic()
    with ThreadPoolExecutor(8) as ex:
        got = list(ex.map(ask, range(8)))
    assert len(calls) == 1  # one load, not one per queued caller
    assert all(e is not None for e in got)
    assert time.monotonic() - t0 < 1.0  # 8 serial loads would take 1.6 s
    assert any("connect timeout" in str(e) for e in got)
