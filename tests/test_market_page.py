"""market._page (2026-12-19): a Bybit rate-limit refusal (retCode 10006 → ccxt RateLimitExceeded) is asked again after a
wait, so a paper fill check survives the Screener's scan bursting on the same IP; a refusal that lasts still raises."""
import ccxt
import pytest

from edgewise.data import market


def test_retries_a_rate_limit_then_returns(monkeypatch) -> None:
    monkeypatch.setattr(market.time, "sleep", lambda s: None)
    calls = []

    def fetch():
        calls.append(1)
        if len(calls) < 3:
            raise ccxt.RateLimitExceeded('bybit {"retCode":10006,"retMsg":"Too many visits."}')
        return [[1, 2, 3, 1, 2, 5]]

    assert market._page(fetch) == [[1, 2, 3, 1, 2, 5]] and len(calls) == 3


def test_a_lasting_refusal_still_raises(monkeypatch) -> None:
    monkeypatch.setattr(market.time, "sleep", lambda s: None)

    def fetch():
        raise ccxt.RateLimitExceeded("bybit 10006")

    with pytest.raises(ccxt.RateLimitExceeded):
        market._page(fetch)
