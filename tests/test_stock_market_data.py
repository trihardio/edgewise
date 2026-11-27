"""Stock analysis → Market data stand-ins: closing queue, daily pressure estimate; and IHSG's Yahoo symbol."""
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from edgewise.data import instruments
from edgewise.research import stock

TICKS = [{"below": 200, "tick": 1}, {"below": 500, "tick": 2}, {"below": 2000, "tick": 5}, {"below": 5000, "tick": 10},
         {"below": None, "tick": 25}]


def test_closing_queue_newest_first_and_zero_side_is_none(tmp_path, monkeypatch):
    rows = [  # 2 days for AAAA; the 2nd closed locked at the upper limit: no offer queued
        {"date": pd.Timestamp("2026-11-23"), "code": "AAAA", "close": 3070.0, "bid": 3070.0, "bid_vol": 300.0, "offer": 3080.0, "offer_vol": 100.0},
        {"date": pd.Timestamp("2026-11-24"), "code": "AAAA", "close": 3100.0, "bid": 3100.0, "bid_vol": 5000.0, "offer": 0.0, "offer_vol": 0.0},
        {"date": pd.Timestamp("2026-11-24"), "code": "BBBB", "close": 50.0, "bid": 49.0, "bid_vol": 1.0, "offer": 50.0, "offer_vol": 1.0},
    ]
    pd.DataFrame(rows).to_parquet(tmp_path / "idx_official.parquet")
    monkeypatch.setattr(stock.bdata, "CACHE", tmp_path)
    ctx = SimpleNamespace(idx_cfg={"lot_size": 100, "tick_size_bands": TICKS})
    q = stock.closing_queue(ctx, "AAAA")
    new, old = q["rows"]
    assert new["date"] == "2026-11-24" and new["offer"] is None and new["offer_lots"] == 0 and new["bid_share_pct"] == 100
    assert new["spread_ticks"] is None
    assert old["bid_lots"] == 3 and old["offer_lots"] == 1 and old["bid_share_pct"] == 75 and old["spread_ticks"] == 1
    assert stock.closing_queue(ctx, "ZZZZ") is None


def test_pressure_is_close_location_times_value():
    # day 0: close at the high (+1), day 1: at the low (-1), day 2: middle (0), day 3: no range (0)
    high, low, close = np.array([10., 10., 10., 10.]), np.array([8., 8., 8., 10.]), np.array([10., 8., 9., 10.])
    ctx = SimpleNamespace(bars=lambda t, i: {"high": high, "low": low, "close": close},
                          p={"value": pd.DataFrame({"X": [100., 50., 70., 30.]})},
                          dates=pd.DatetimeIndex(["2026-11-18", "2026-11-19", "2026-11-20", "2026-11-23"]))
    p = stock.pressure(ctx, "X", 3)
    assert [r["net"] for r in p["rows"]] == [0.0, 0.0, -50.0, 100.0]  # newest first
    assert p["net_20"] == pytest.approx(50.0) and p["positive"] == 1 and p["value_20"] == 250.0


def test_ihsg_maps_to_yahoo_caret_symbol():
    assert instruments.yahoo_symbol("IDX:COMPOSITE") == "^JKSE"
    assert instruments.yahoo_symbol("IDX:BBRI") == "BBRI.JK"


@pytest.mark.parametrize("logged,kind,text", [
    ("YFRateLimitError('Too Many Requests. Rate limited. Try after a while.')", "SourceDown", "Yahoo refused"),
    ("DNSError('Failed to perform, curl: (6) Could not resolve host')", "SourceDown", "Yahoo refused"),
    ("YFPricesMissingError('possibly delisted; no price data found')", "DataError", "possibly delisted"),
    (None, "DataError", "no data from yfinance for BBCA.JK 1h. Note"),
])
def test_yahoo_failure_keeps_the_reason_yfinance_only_logs(monkeypatch, logged, kind, text):
    import logging
    import sys

    from edgewise.data import market

    def download(ticker, **_):
        logging.getLogger("yfinance").error("['OTHER.JK']: YFRateLimitError('a parallel download')")
        if logged:
            logging.getLogger("yfinance").error(f"['{ticker}']: {logged}")
        return pd.DataFrame()
    monkeypatch.setitem(sys.modules, "yfinance", SimpleNamespace(download=download))
    with pytest.raises(market.DataError) as e:
        market._yfinance("BBCA.JK", "1h", "2025-01-01", None)
    assert type(e.value).__name__ == kind and text in str(e.value)
