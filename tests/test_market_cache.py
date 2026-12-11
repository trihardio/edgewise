"""load_ohlcv's disk cache keeps closed historical windows only (its own comment); a window that ends in the future is
still growing, so a copy of it would freeze the bars at the first read."""
import pandas as pd
import pytest

from edgewise.data import market


def _bars(n: int) -> pd.DataFrame:
    idx = pd.date_range("2026-01-01", periods=n, freq="1D", tz="UTC", name="time")
    return pd.DataFrame({"open": 1.0, "high": 2.0, "low": 0.5, "close": 1.5, "volume": 10.0}, index=idx)


@pytest.fixture
def fetched(monkeypatch, tmp_path):
    calls: list[int] = []
    monkeypatch.setattr(market, "CACHE", tmp_path)

    def fake(ticker, tf, start, end, session=False):
        calls.append(len(calls) + 1)
        return _bars(10 + len(calls))  # every fetch has one more bar than the last

    monkeypatch.setattr(market, "_yfinance", fake)
    return calls


def test_a_window_that_ended_in_the_past_is_read_from_disk_the_second_time(fetched):
    first = market.load_ohlcv("NASDAQ:AAPL", "1d", "2026-01-01", "2026-01-20")
    again = market.load_ohlcv("NASDAQ:AAPL", "1d", "2026-01-01", "2026-01-20")
    assert len(fetched) == 1 and len(first) == len(again) == 11


def test_a_window_that_ends_in_the_future_is_fetched_again_not_frozen(fetched):
    market.load_ohlcv("NASDAQ:AAPL", "1d", "2026-01-01", "2099-01-01")
    second = market.load_ohlcv("NASDAQ:AAPL", "1d", "2026-01-01", "2099-01-01")
    assert len(fetched) == 2 and len(second) == 12


def test_a_date_object_or_an_aware_end_does_not_break_the_check():
    import datetime as dt

    assert market._is_closed(dt.date(2026, 1, 20)) and market._is_closed("2026-01-20T05:00:00+02:00")
    assert not market._is_closed(dt.date(2099, 1, 1)) and not market._is_closed(None) and not market._is_closed("")
