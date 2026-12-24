"""Shared fetch helpers for the Quant modules: a plain HTTP GET and daily closes from Yahoo."""

from __future__ import annotations

import json
import threading
import time
import urllib.parse
import urllib.request
from typing import Any

import pandas as pd

from lemma.data.market import DataError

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
    # added 2026-12-05 for the World map, each checked on Yahoo that day for daily bars to 2026-12-03 or later. History
    # starts: OMXS30 2008, OMXC25 2016, OMXH25 2013, PSI 2013, Baltic indexes 2013 (Riga 2019), the rest 1997 or earlier.
    # Still no usable history: Poland, Czechia, Hungary, Saudi Arabia, Qatar, UAE, Egypt, Chile, Argentina, Thailand,
    # Philippines, Vietnam, Pakistan, Colombia, Peru, Russia.
    "FTSEMIB": ("FTSE MIB (Italy)", "FTSEMIB.MI"), "OMXS30": ("OMX Stockholm 30 (Sweden)", "^OMX"),
    "OBX": ("OBX (Norway)", "OBX.OL"), "OMXC25": ("OMX Copenhagen 25 (Denmark)", "^OMXC25"),
    "OMXH25": ("OMX Helsinki 25 (Finland)", "^OMXH25"), "BEL20": ("BEL 20 (Belgium)", "^BFX"),
    "ATX": ("ATX (Austria)", "^ATX"), "ISEQ": ("ISEQ All-Share (Ireland)", "^ISEQ"), "PSI": ("PSI (Portugal)", "PSI20.LS"),
    "ATHEX": ("Athens General (Greece)", "GD.AT"), "BIST100": ("BIST 100 (Turkey)", "XU100.IS"),
    "OMXT": ("OMX Tallinn (Estonia)", "^OMXTGI"), "OMXR": ("OMX Riga (Latvia)", "^OMXRGI"),
    "OMXV": ("OMX Vilnius (Lithuania)", "^OMXVGI"),
}
# Display groups (Seasonality's picker): every asset in exactly one, checked by tests/test_quant.py.
GROUPS: dict[str, list[str]] = {
    "US indexes": ["NQ", "ES", "RTY"],
    "Asia-Pacific": ["IHSG", "NIKKEI", "SHANGHAI", "HSI", "KOSPI", "TAIEX", "SENSEX", "NIFTY", "ASX200", "STI", "KLCI",
                     "NZX50"],
    "Europe": ["FTSE", "DAX", "CAC", "STOXX50", "AEX", "SMI", "IBEX", "FTSEMIB", "OMXS30", "OBX", "OMXC25", "OMXH25",
               "BEL20", "ATX", "ISEQ", "PSI", "ATHEX", "BIST100", "OMXT", "OMXR", "OMXV"],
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
# The World map's Markets layer: one stock index per economy, keyed by the map's ISO 3166 alpha-3 code
# (EMU = euro area). India has two; Nifty 50 is the one traded more. Thailand, Philippines, Vietnam: no Yahoo history.
MARKET_OF: dict[str, str] = {
    "USA": "ES", "IDN": "IHSG", "JPN": "NIKKEI", "CHN": "SHANGHAI", "HKG": "HSI", "KOR": "KOSPI", "TWN": "TAIEX",
    "IND": "NIFTY", "AUS": "ASX200", "SGP": "STI", "MYS": "KLCI", "NZL": "NZX50", "GBR": "FTSE", "DEU": "DAX",
    "FRA": "CAC", "EMU": "STOXX50", "NLD": "AEX", "CHE": "SMI", "ESP": "IBEX", "CAN": "TSX", "BRA": "BOVESPA",
    "MEX": "IPC", "ISR": "TA125", "ZAF": "JSE40",
    "ITA": "FTSEMIB", "SWE": "OMXS30", "NOR": "OBX", "DNK": "OMXC25", "FIN": "OMXH25", "BEL": "BEL20", "AUT": "ATX",
    "IRL": "ISEQ", "PRT": "PSI", "GRC": "ATHEX", "TUR": "BIST100", "EST": "OMXT", "LVA": "OMXR", "LTU": "OMXV",
}
CLOSES_TTL = 900  # daily bars: 15 minutes is fresh enough and keeps Yahoo calls rare
_memo: dict[str, tuple[float, pd.Series]] = {}
_lock = threading.Lock()


def get(url: str, params: dict[str, Any] | None = None, timeout: float = 30) -> bytes:
    if params:
        url = f"{url}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers={"User-Agent": "Lemma", "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def get_json(url: str, params: dict[str, Any] | None = None, timeout: float = 30) -> Any:
    return json.loads(get(url, params, timeout))


def asset(key: str) -> tuple[str, str]:
    try:
        return ASSETS[key.upper()]
    except KeyError:
        raise DataError(f"Unknown asset '{key[:20]}'. Known: {', '.join(ASSETS)}.") from None


def whole_days(yahoo: str, d: pd.DataFrame) -> pd.DataFrame:
    """A coin trades every day, yet Yahoo's daily history can lack one that has closed (BTC and ETH, 23 December 2026), and
    a one-day change then spans two days. Days missing from the last week are rebuilt from Yahoo's hourly bars."""
    if not yahoo.endswith("-USD") or d.empty:
        return d
    day = pd.Timedelta(days=1)
    last = max(d.index[-1].normalize(), pd.Timestamp.now("UTC").normalize() - day)
    missing = pd.date_range(last - 7 * day, last).difference(d.index.normalize())
    if missing.empty:
        return d
    import yfinance as yf

    try:
        h = yf.Ticker(yahoo).history(start=missing[0], end=missing[-1] + day, interval="1h", auto_adjust=False)
        days = h.resample("1D").agg({"Open": "first", "High": "max", "Low": "min", "Close": "last"})
        days = days[(h["Close"].resample("1D").count() >= 20) & days.index.isin(missing)]
    except Exception:  # noqa: BLE001 - the daily bars stand as Yahoo gave them
        return d
    return pd.concat([d, days[list(d.columns)]]).sort_index()


def closes(yahoo: str) -> pd.Series:
    """Every daily close Yahoo has, oldest first, indexed by date (no timezone). The last bar may be today's, unfinished."""
    with _lock:
        hit = _memo.get(yahoo)
        if hit and time.monotonic() - hit[0] < CLOSES_TTL:
            return hit[1]
    import yfinance as yf  # slow import, only needed on a cache miss

    s = pd.Series(dtype=float)
    for attempt in (1, 2):  # one dropped call would blank the asset's row until the cache runs out
        try:
            s = whole_days(yahoo, yf.Ticker(yahoo).history(period="max", auto_adjust=False)[["Close"]].dropna())["Close"]
        except Exception:
            if attempt == 2:
                raise
        if not s.empty:
            break
        if attempt == 1:
            time.sleep(1.5)
    if s.empty:
        raise DataError(f"Yahoo returned no daily bars for {yahoo}.")
    s.index = pd.DatetimeIndex(s.index).tz_localize(None).normalize()
    s = s[~s.index.duplicated(keep="last")].astype(float)
    with _lock:
        _memo[yahoo] = (time.monotonic(), s)
    return s
