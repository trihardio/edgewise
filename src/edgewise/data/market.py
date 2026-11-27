"""OHLCV loading for every market, with a local cache.

Symbols (TradingView style):
  IDX:BBRI            → yfinance BBRI.JK
  NASDAQ:NVDA, NYSE:X, AMEX:X, US:X → yfinance
  FX:EURUSD, TVC:DXY, COMEX:GC1!, NYMEX:CL1! … → yfinance via data/instruments.py (EURUSD=X, GC=F)
  BINANCE:BTCUSDT, BYBIT:…, OKX:…, COINBASE:… → ccxt (spot)
  BINANCE:BTCUSDT.P, BYBIT:BTCUSDT.P            → ccxt (USDT linear perpetual, TradingView's `.P`)
  CSV:path/to/file.csv → local file (columns: time, open, high, low, close, volume)
  SYNTH:demo          → synthetic data (offline demos and tests)

All frames: UTC DatetimeIndex, columns open/high/low/close/volume (lowercase).
"""

from __future__ import annotations

import hashlib
import logging
import threading
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from edgewise.data import instruments

ROOT = Path(__file__).resolve().parents[3]
CACHE = ROOT / "data" / "cache"
US_EXCHANGES = {"NASDAQ", "NYSE", "AMEX", "ARCA", "BATS", "US"}
CEX = {"BINANCE": "binance", "BYBIT": "bybit", "OKX": "okx", "COINBASE": "coinbase", "KRAKEN": "kraken"}
QUOTES = ("USDT", "USDC", "FDUSD", "BUSD", "USD", "BTC", "ETH")
YF_INTERVAL = {"1m": "1m", "5m": "5m", "15m": "15m", "30m": "30m", "1h": "60m", "60m": "60m",
               "1d": "1d", "d": "1d", "1w": "1wk", "w": "1wk"}
# intervals a source lacks, built from a finer one (Yahoo has no 3m, 2h, 3h, 4h; Binance has no 3h)
RESAMPLE = {"3m": ("1m", "3min"), "2h": ("1h", "2h"), "3h": ("1h", "3h"), "4h": ("1h", "4h"), "8h": ("1h", "8h"),
            "12h": ("1h", "12h")}
MARKETS_TTL = 86_400  # a venue's market list (new listings) is reloaded once a day
_clients: dict[str, tuple[Any, float]] = {}
_clients_lock = threading.Lock()


class DataError(RuntimeError):
    pass


class SourceDown(DataError):
    """The source refused or could not be reached (rate limit, network): every symbol fails the same way, so a
    batch stops instead of asking for the rest (more requests keep Yahoo's block going)."""


_DOWN = ("YFRateLimitError", "Too Many Requests", "DNSError", "curl: (", "ConnectionError", "Timeout")


class _YfErrors(logging.Handler):
    """yfinance.download logs the reason a ticker failed (`['BBCA.JK']: YFRateLimitError(...)`) and returns an
    empty frame; keep that line for one ticker. Filtering by ticker keeps parallel downloads apart."""

    def __init__(self, ticker: str) -> None:
        super().__init__(logging.ERROR)
        self.tag, self.why = f"'{ticker}'", ""

    def emit(self, record: logging.LogRecord) -> None:
        msg = record.getMessage()
        if msg.startswith("[") and self.tag in msg.split("]:", 1)[0]:
            self.why = msg.split("]: ", 1)[-1]


def load_ohlcv(symbol: str, timeframe: str, start: str | None = None, end: str | None = None,
               use_cache: bool = True) -> pd.DataFrame:
    tf = timeframe.lower()
    prefix, _, ticker = symbol.partition(":") if ":" in symbol else ("", "", symbol)
    prefix = prefix.upper()
    if prefix == "SYNTH":
        return synthetic(ticker or "demo", tf, start=start)
    if prefix == "CSV":
        return _clean(pd.read_csv(ROOT / ticker if not Path(ticker).is_absolute() else ticker))

    # "|s": cached bars built before session-anchored resampling (2026-11-27) are not reused
    key = hashlib.md5(f"{symbol}|{tf}|{start}|{end}{'|s' if tf in RESAMPLE else ''}".encode()).hexdigest()[:12]
    cache_file = CACHE / f"{symbol.replace(':', '-').replace('/', '')}_{tf}_{key}.csv"
    if use_cache and cache_file.exists() and end:  # only cache closed historical windows
        return _tag(_clean(pd.read_csv(cache_file)), symbol)

    if prefix == "IDX":
        df = _yfinance(instruments.yahoo_symbol(symbol), tf, start, end, session=True)  # BBRI.JK; IDX:COMPOSITE is ^JKSE
    elif prefix in US_EXCHANGES or prefix == "":
        df = _yfinance(ticker.replace(".", "-"), tf, start, end, session=True)  # Yahoo writes share classes as BRK-B
    elif prefix in instruments.MARKET_OF_PREFIX:  # forex, commodity futures: Yahoo
        df = _yfinance(instruments.yahoo_symbol(symbol), tf, start, end)
    elif prefix in CEX:
        df = _ccxt(CEX[prefix], ticker, tf, start, end)
    else:
        raise DataError(f"unknown symbol prefix '{prefix}' in {symbol}")
    if use_cache and end:
        CACHE.mkdir(parents=True, exist_ok=True)
        df.reset_index().to_csv(cache_file, index=False)
    return _tag(df, symbol)


def _tag(df: pd.DataFrame, symbol: str) -> pd.DataFrame:
    """Name the bars: per-stock context the bars cannot show (foreign flow, `data/foreign.py`) is looked up by it."""
    df.attrs["symbol"] = symbol
    return df


def _clean(df: pd.DataFrame) -> pd.DataFrame:
    df = df.rename(columns={c: c.lower() for c in df.columns})
    tcol = next((c for c in ("time", "timestamp", "date", "datetime", "index") if c in df.columns), None)
    if tcol is not None:
        df = df.set_index(tcol)
    df.index = pd.to_datetime(df.index, utc=True)
    df = df[["open", "high", "low", "close", "volume"]].astype(float)
    df = df[~df.index.duplicated()].sort_index().dropna(subset=["open", "high", "low", "close"])
    df.index.name = "time"
    return df


def _ccxt_pair(t: str) -> str:
    if "/" in t:
        return t
    for q in QUOTES:
        if t.upper().endswith(q) and len(t) > len(q):
            return f"{t[:-len(q)].upper()}/{q}"
    raise DataError(f"can't split '{t}' into base/quote; write it like BTC/USDT")


def ccxt_client(venue: str) -> Any:
    """One ccxt client per venue with its market list loaded (about 1.5 s), reused for a day, so a candle request
    no longer pays that load. shortcut: the client is shared by the API's worker threads; ccxt's sync client is not
    documented as thread-safe, but plain GETs through its requests session are. Go per-thread if errors show up."""
    with _clients_lock:
        hit = _clients.get(venue)
        if hit and time.monotonic() - hit[1] < MARKETS_TTL:
            return hit[0]
    try:
        import ccxt
    except ImportError as e:
        raise DataError("ccxt not installed: run `make setup`") from e
    ex = getattr(ccxt, venue)({"enableRateLimit": True})
    ex.load_markets()
    with _clients_lock:
        _clients[venue] = (ex, time.monotonic())
    return ex


def ccxt_symbol(ex: Any, ticker: str) -> str:
    """TradingView ticker -> ccxt symbol by the venue's own market id: BTCUSDT -> BTC/USDT (spot),
    BTCUSDT.P -> BTC/USDT:USDT (linear perpetual), 1000PEPEUSDT.P -> 1000PEPE/USDT:USDT. An id the venue doesn't
    list (OKX and Coinbase ids carry dashes) falls back to splitting off the quote."""
    perp = ticker.upper().endswith(".P")
    raw = ticker[:-2] if perp else ticker
    if "/" in raw:
        return raw
    for m in (getattr(ex, "markets_by_id", None) or {}).get(raw.upper(), []):
        if (m.get("swap") and m.get("linear")) if perp else m.get("spot"):
            return m["symbol"]
    pair = _ccxt_pair(raw)
    return f"{pair}:{pair.split('/')[1]}" if perp else pair


def _yfinance(ticker: str, tf: str, start: str | None, end: str | None, session: bool = False) -> pd.DataFrame:
    """`session`: a stock market with one session a day; built bars (2h, 3h, 4h, 3m) start at its open, like TradingView."""
    try:
        import yfinance as yf
    except ImportError as e:
        raise DataError("yfinance not installed: run `make setup`") from e
    base_tf, rule = RESAMPLE.get(tf, (tf, None))
    interval = YF_INTERVAL.get(base_tf)
    if interval is None:
        raise DataError(f"timeframe '{tf}' not supported for stocks (use 1m..1h, 2h/4h/8h/12h, 1d, 1w)")
    log, grab = logging.getLogger("yfinance"), _YfErrors(ticker)
    log.addHandler(grab)
    try:
        df = yf.download(ticker, start=start, end=end, interval=interval, auto_adjust=True,
                         progress=False, multi_level_index=False)
    finally:
        log.removeHandler(grab)
    if df is None or df.empty:
        if any(k in grab.why for k in _DOWN):
            raise SourceDown(f"Yahoo refused or could not be reached ({grab.why[:140]}). Yahoo throttles after "
                             "many requests in a row; wait 15-60 minutes and run again")
        raise DataError(f"no data from yfinance for {ticker} {tf}" + (f" ({grab.why[:160]})" if grab.why else "")
                        + ". Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)")
    df = _clean(df)
    return (_resample_session(df, rule) if session else _resample(df, rule)) if rule else df


def _ccxt(exchange: str, ticker: str, tf: str, start: str | None, end: str | None) -> pd.DataFrame:
    ex = ccxt_client(exchange)
    pair = ccxt_symbol(ex, ticker)
    if getattr(ex, "timeframes", None) and tf not in ex.timeframes and tf in RESAMPLE:  # e.g. 3h on Binance
        base, rule = RESAMPLE[tf]
        return _resample(_ccxt(exchange, ticker, base, start, end), rule)
    since = int(pd.Timestamp(start or "2020-01-01", tz="UTC").timestamp() * 1000)
    until = int(pd.Timestamp(end, tz="UTC").timestamp() * 1000) if end else None
    rows: list[list] = []
    while True:
        batch = ex.fetch_ohlcv(pair, timeframe=tf, since=since, limit=1000)
        if not batch:
            break
        rows += batch
        since = batch[-1][0] + 1
        if (until and since >= until) or len(batch) < 2:
            break
    if not rows:
        raise DataError(f"no data from {exchange} for {pair} {tf}")
    df = pd.DataFrame(rows, columns=["time", "open", "high", "low", "close", "volume"])
    df["time"] = pd.to_datetime(df["time"], unit="ms", utc=True)
    df = _clean(df)
    return df[df.index < pd.Timestamp(end, tz="UTC")] if end else df


AGG = {"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum"}


def _resample(df: pd.DataFrame, rule: str) -> pd.DataFrame:
    return df.resample(rule, label="left", closed="left").agg(AGG).dropna()


def _resample_session(df: pd.DataFrame, rule: str) -> pd.DataFrame:
    """Bars counted from each day's first bar, as TradingView does for stocks: IDX 2h bars start 09:00, 11:00, 13:00
    Jakarta and US 2h bars 09:30, 11:30, 13:30, 15:30 New York, not on the UTC hour. Both sessions fall inside one UTC
    day, so the day's first bar is its open (the lunch break leaves fewer bars, never a shifted start)."""
    if df.empty:
        return df
    step = pd.Timedelta(rule)
    t = df.index.to_series()
    first = t.groupby(t.dt.floor("D")).transform("min")
    start = first + ((t - first) // step) * step
    out = df.groupby(start.values).agg(AGG).dropna()
    out.index = pd.DatetimeIndex(out.index, tz="UTC", name="time")
    return out


def synthetic(name: str = "demo", tf: str = "4h", n: int = 3000, start: str | None = None,
              seed: int | None = None) -> pd.DataFrame:
    """Regime-switching random walk with trends, chop and volatility clusters. Offline only."""
    seed = seed if seed is not None else int(hashlib.md5(name.encode()).hexdigest()[:8], 16) % 2**32
    rng = np.random.default_rng(seed)
    freq = {"1m": "1min", "3m": "3min", "5m": "5min", "15m": "15min", "30m": "30min", "1h": "1h", "2h": "2h", "3h": "3h",
            "4h": "4h", "1d": "1D", "1w": "7D"}.get(tf, "4h")
    idx = pd.date_range(start or "2021-01-01", periods=n, freq=freq, tz="UTC")
    drift = np.repeat(rng.choice([-0.0015, 0.0, 0.0018], size=n // 150 + 1), 150)[:n]
    vol = np.repeat(rng.uniform(0.006, 0.02, size=n // 200 + 1), 200)[:n]
    rets = drift + vol * rng.standard_t(4, size=n) / 1.4
    close = 100 * np.exp(np.cumsum(rets))
    open_ = np.r_[close[0], close[:-1]] * (1 + rng.normal(0, 0.001, n))
    wick = np.abs(rng.normal(0, vol, n)) * close
    high = np.maximum(open_, close) + wick * rng.uniform(0.2, 1.0, n)
    low = np.minimum(open_, close) - wick * rng.uniform(0.2, 1.0, n)
    volume = rng.lognormal(10, 0.5, n) * (1 + 5 * np.abs(rets))
    return pd.DataFrame({"open": open_, "high": high, "low": low, "close": close, "volume": volume},
                        index=pd.DatetimeIndex(idx, name="time"))


def now_utc() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%d")
