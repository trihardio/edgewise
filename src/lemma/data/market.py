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

import contextlib
import hashlib
import logging
import threading
import time
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from lemma.core.files import replace_text
from lemma.data import binance_budget, instruments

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
_building: dict[str, threading.Lock] = {}  # one market-list load per venue at a time (ccxt_client)
_failed: dict[str, tuple[float, Exception]] = {}  # venue -> (when its last market-list load failed, the error)
_yahoo_turn = threading.Lock()
_yahoo: dict[str, Any] = {"up": False, "failed": (0.0, "")}  # did its last call get through; when the last one did not, and why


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
    # "|t": Binance perp bars cached before they carried the taker share (2026-11-29) are not reused either
    flag = ("|s" if tf in RESAMPLE else "") + ("|t" if prefix == "BINANCE" and ticker.upper().endswith(".P") else "")
    key = hashlib.md5(f"{symbol}|{tf}|{start}|{end}{flag}".encode()).hexdigest()[:12]
    cache_file = CACHE / f"{symbol.replace(':', '-').replace('/', '')}_{tf}_{key}.csv"
    # only closed historical windows are cached: one that ends after today's start is still growing (a copy would freeze it)
    closed = _is_closed(end)
    if use_cache and cache_file.exists() and closed:
        return _tag(_drop_idx_filler(_clean(pd.read_csv(cache_file)), prefix, tf), symbol)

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
    if use_cache and closed:
        CACHE.mkdir(parents=True, exist_ok=True)
        with contextlib.suppress(PermissionError):  # Windows, while somebody reads it: the same closed bars are in there
            replace_text(cache_file, df.reset_index().to_csv(index=False))
    return _tag(_drop_idx_filler(df, prefix, tf), symbol)


def _is_closed(end: Any) -> bool:
    """True when the window ends no later than the start of today (UTC): every bar in it is final."""
    if not end:
        return False
    t = pd.Timestamp(end)
    return (t.tz_localize("UTC") if t.tzinfo is None else t) <= pd.Timestamp.now(tz="UTC").floor("D")


def _drop_idx_filler(df: pd.DataFrame, prefix: str, tf: str) -> pd.DataFrame:
    """Drop IDX daily/weekly rows with no trade (volume 0 and high == low). Yahoo fills Jakarta holidays and
    suspensions this way, mostly 2016-2019 (BBRI 2018: 261 rows, 29 of them flat with no volume), and the filler
    shrank ATR and stretched every n-bar lookback. Intraday bars are left alone: the 09:00 bar has zero volume but
    real prices (vault IDX note)."""
    if prefix != "IDX" or tf not in ("1d", "d", "1w", "w") or df.empty:
        return df
    return df[~((df["volume"] <= 0) & (df["high"] == df["low"]))]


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
    df = df[["open", "high", "low", "close", "volume", *(["taker"] if "taker" in df else [])]].astype(float)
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
        building = _building.setdefault(venue, threading.Lock())
    asked = time.monotonic()
    # Cold callers wait for one load: 8 paper-fill threads each loading Binance's markets took 6.8-15.2 s, one 1.3 s (2026-12-04)
    with building:
        with _clients_lock:
            hit = _clients.get(venue)
            if hit and time.monotonic() - hit[1] < MARKETS_TTL:
                return hit[0]
            failed = _failed.get(venue)
        # A load that failed while this caller queued: share its error. Each queued caller retrying the 10 s connect
        # timeouts in turn hung /api/paper and an API reload for 7+ minutes (2026-12-05). A later caller tries again.
        if failed and failed[0] >= asked:
            raise DataError(f"{venue}'s market list did not load: {failed[1]}")
        try:
            import ccxt
        except ImportError as e:
            raise DataError("ccxt not installed: run `make setup`") from e
        ex = getattr(ccxt, venue)({"enableRateLimit": True})
        if venue == "binance":
            binance_budget.guard(ex)
        try:
            ex.load_markets()
        except Exception as e:
            with _clients_lock:
                _failed[venue] = (time.monotonic(), e)
            raise
        with _clients_lock:
            _clients[venue] = (ex, time.monotonic())
            _failed.pop(venue, None)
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
    """Bars from Yahoo (`_yahoo_bars`), one caller at a time until it has answered: yfinance asks for its cookie under one
    lock, up to 30 s a try, so with Yahoo out of reach a list of stocks waited that long for each one in turn. Who queued
    behind a failure gets its error, as in ccxt_client; a later caller tries again."""
    if not _yahoo["up"]:
        asked = time.monotonic()
        with _yahoo_turn:
            at, why = _yahoo["failed"]
            if at >= asked:
                raise SourceDown(why)
            if not _yahoo["up"]:
                return _yahoo_bars(ticker, tf, start, end, session)
    return _yahoo_bars(ticker, tf, start, end, session)


def _yahoo_bars(ticker: str, tf: str, start: str | None, end: str | None, session: bool) -> pd.DataFrame:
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
    level = log.level
    log.addHandler(grab)
    # other modules mute yfinance (level CRITICAL) against delisted-ticker noise, which also hid the reason from `grab`:
    # a rate limit then read as "no data" and batches did not stop (D-078). Listen at ERROR for this call.
    # shortcut: threads restore each other's saved level, so a parallel batch can leave it at ERROR (more log noise,
    # never a lost reason); move to a counted lock if that noise shows up
    if log.getEffectiveLevel() > logging.ERROR:
        log.setLevel(logging.ERROR)
    try:
        df = yf.download(ticker, start=start, end=end, interval=interval, auto_adjust=True,
                         progress=False, multi_level_index=False)
    finally:
        log.removeHandler(grab)
        log.setLevel(level)
    empty = df is None or df.empty
    if empty and any(k in grab.why for k in _DOWN):
        why = (f"Yahoo refused or could not be reached ({grab.why[:140]}). Yahoo throttles after "
               "many requests in a row; wait 15-60 minutes and run again")
        _yahoo.update(up=False, failed=(time.monotonic(), why))
        raise SourceDown(why)
    _yahoo["up"] = True
    if empty:
        raise DataError(f"no data from yfinance for {ticker} {tf}" + (f" ({grab.why[:160]})" if grab.why else "")
                        + ". Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)")
    df = _clean(df)
    return (_resample_session(df, rule) if session else _resample(df, rule)) if rule else df


def _page(fetch: Callable[[], Any]) -> Any:
    """One candle page, asked again after a rate-limit refusal. Bybit limits by IP, and the Screener's scan shares this
    IP: a burst gets retCode 10006, which ccxt raises as RateLimitExceeded. Paper fill checks then failed for a check
    (2026-12-18, KAITOUSDT.P). Same waits as the scan's own Bybit fetch (screener/scan.py)."""
    import ccxt

    for wait in (0.5, 1.5, 3.0, None):
        try:
            return fetch()
        except (ccxt.RateLimitExceeded, ccxt.DDoSProtection):
            if wait is None:
                raise
            time.sleep(wait)
    return None  # not reached: the last wait re-raises


def _ccxt(exchange: str, ticker: str, tf: str, start: str | None, end: str | None) -> pd.DataFrame:
    ex = ccxt_client(exchange)
    pair = ccxt_symbol(ex, ticker)
    if getattr(ex, "timeframes", None) and tf not in ex.timeframes and tf in RESAMPLE:  # e.g. 3h on Binance
        base, rule = RESAMPLE[tf]
        return _resample(_ccxt(exchange, ticker, base, start, end), rule)
    since = int(pd.Timestamp(start or "2020-01-01", tz="UTC").timestamp() * 1000)
    until = int(pd.Timestamp(end, tz="UTC").timestamp() * 1000) if end else None
    rows: list[list] = []
    binance, limit = exchange == "binance", 1000
    # Binance's own perp candles also say how much was bought at market; ccxt's fetch_ohlcv drops it. Share of volume.
    perp = ex.market(pair)["id"] if binance and ticker.upper().endswith(".P") else None
    while True:
        if binance:  # it charges by the limit asked for, not by the bars returned: ask only for what is left
            left = (until or time.time() * 1000) - since
            limit = min(1000, max(2, int(left // (ex.parse_timeframe(tf) * 1000)) + 2))
        if perp:
            raw = _page(lambda s=since, n=limit: ex.fapiPublicGetKlines({"symbol": perp, "interval": ex.timeframes[tf],
                                                                       "startTime": s, "limit": n}))
            batch = [[int(r[0]), *map(float, r[1:6]), float(r[9]) / float(r[5]) if float(r[5]) else float("nan")] for r in raw]
        else:
            batch = _page(lambda s=since, n=limit: ex.fetch_ohlcv(pair, timeframe=tf, since=s, limit=n))
        if not batch:
            break
        rows += batch
        since = batch[-1][0] + 1
        # Binance fills every page it can, so a short one is the last; other venues cap pages below 1000
        if (until and since >= until) or len(batch) < (limit if binance else 2):
            break
    if not rows:
        raise DataError(f"no data from {exchange} for {pair} {tf}")
    df = pd.DataFrame(rows, columns=["time", "open", "high", "low", "close", "volume", *(["taker"] if perp else [])])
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
