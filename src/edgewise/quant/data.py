"""Shared fetch helpers for the Quant modules: a plain HTTP GET and daily closes from Yahoo."""

from __future__ import annotations

import json
import threading
import time
import urllib.parse
import urllib.request
from typing import Any

import pandas as pd

from edgewise.data.market import DataError

# Price assets of the Quant screens: key → (name, Yahoo symbol). Indices are the cash index, not the future.
ASSETS: dict[str, tuple[str, str]] = {
    "NQ": ("Nasdaq 100", "^NDX"), "ES": ("S&P 500", "^GSPC"), "RTY": ("Russell 2000", "^RUT"),
    "IHSG": ("IDX Composite", "^JKSE"), "XAU": ("Gold", "GC=F"), "XAG": ("Silver", "SI=F"),
    "WTI": ("WTI crude", "CL=F"), "DXY": ("Dollar index", "DX-Y.NYB"), "EURUSD": ("EUR/USD", "EURUSD=X"),
    "USDJPY": ("USD/JPY", "JPY=X"), "USDIDR": ("USD/IDR", "IDR=X"), "BTC": ("Bitcoin", "BTC-USD"),
    "ETH": ("Ethereum", "ETH-USD"),
    # world stock indexes, each checked on Yahoo 2026-11-26 for daily history back to 2007 or earlier (JSE Top 40: 2017).
    # Left out, no history on Yahoo: CSI 300, Thailand SET, Philippines PSEi, Argentina Merval, Vietnam VN-Index.
    "NIKKEI": ("Nikkei 225 (Japan)", "^N225"), "SHANGHAI": ("Shanghai Composite (China)", "000001.SS"),
    "HSI": ("Hang Seng (Hong Kong)", "^HSI"), "KOSPI": ("KOSPI (South Korea)", "^KS11"),
    "TAIEX": ("TAIEX (Taiwan)", "^TWII"), "SENSEX": ("Sensex (India)", "^BSESN"), "NIFTY": ("Nifty 50 (India)", "^NSEI"),
    "ASX200": ("ASX 200 (Australia)", "^AXJO"), "STI": ("Straits Times (Singapore)", "^STI"),
    "KLCI": ("KLCI (Malaysia)", "^KLSE"), "NZX50": ("NZX 50 (New Zealand)", "^NZ50"),
    "FTSE": ("FTSE 100 (UK)", "^FTSE"), "DAX": ("DAX (Germany)", "^GDAXI"), "CAC": ("CAC 40 (France)", "^FCHI"),
    "STOXX50": ("Euro Stoxx 50 (euro area)", "^STOXX50E"), "AEX": ("AEX (Netherlands)", "^AEX"),
    "SMI": ("SMI (Switzerland)", "^SSMI"), "IBEX": ("IBEX 35 (Spain)", "^IBEX"),
    "TSX": ("S&P/TSX (Canada)", "^GSPTSE"), "BOVESPA": ("Bovespa (Brazil)", "^BVSP"), "IPC": ("IPC (Mexico)", "^MXX"),
    "TA125": ("TA-125 (Israel)", "^TA125.TA"), "JSE40": ("JSE Top 40 (South Africa)", "^JN0U.JO"),
}
# Display groups (Seasonality's picker): every asset in exactly one, checked by tests/test_quant.py.
GROUPS: dict[str, list[str]] = {
    "US indexes": ["NQ", "ES", "RTY"],
    "Asia-Pacific": ["IHSG", "NIKKEI", "SHANGHAI", "HSI", "KOSPI", "TAIEX", "SENSEX", "NIFTY", "ASX200", "STI", "KLCI",
                     "NZX50"],
    "Europe": ["FTSE", "DAX", "CAC", "STOXX50", "AEX", "SMI", "IBEX"],
    "Americas": ["TSX", "BOVESPA", "IPC"],
    "Middle East & Africa": ["TA125", "JSE40"],
    "Commodities": ["XAU", "XAG", "WTI"],
    "Forex": ["DXY", "EURUSD", "USDJPY", "USDIDR"],
    "Crypto": ["BTC", "ETH"],
}
GROUP_OF = {k: g for g, keys in GROUPS.items() for k in keys}
# The Overview returns table: the original 13. With the 23 world indexes its first load took 44 s and Yahoo dropped
# XAG (measured 2026-11-26); the world indexes stay in Seasonality and the distribution picker.
RETURNS = ["NQ", "ES", "RTY", "IHSG", "XAU", "XAG", "WTI", "DXY", "EURUSD", "USDJPY", "USDIDR", "BTC", "ETH"]
CLOSES_TTL = 900  # daily bars: 15 minutes is fresh enough and keeps Yahoo calls rare
_memo: dict[str, tuple[float, pd.Series]] = {}
_lock = threading.Lock()


def get(url: str, params: dict[str, Any] | None = None, timeout: float = 30) -> bytes:
    if params:
        url = f"{url}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers={"User-Agent": "Edgewise", "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def get_json(url: str, params: dict[str, Any] | None = None, timeout: float = 30) -> Any:
    return json.loads(get(url, params, timeout))


def asset(key: str) -> tuple[str, str]:
    try:
        return ASSETS[key.upper()]
    except KeyError:
        raise DataError(f"Unknown asset '{key[:20]}'. Known: {', '.join(ASSETS)}.") from None


def closes(yahoo: str) -> pd.Series:
    """Every daily close Yahoo has, oldest first, indexed by date (no timezone). The last bar may be today's, unfinished."""
    with _lock:
        hit = _memo.get(yahoo)
        if hit and time.monotonic() - hit[0] < CLOSES_TTL:
            return hit[1]
    import yfinance as yf  # slow import, only needed on a cache miss

    s = yf.Ticker(yahoo).history(period="max", auto_adjust=False)["Close"].dropna()
    if s.empty:
        raise DataError(f"Yahoo returned no daily bars for {yahoo}.")
    s.index = pd.DatetimeIndex(s.index).tz_localize(None).normalize()
    s = s[~s.index.duplicated(keep="last")].astype(float)
    with _lock:
        _memo[yahoo] = (time.monotonic(), s)
    return s
