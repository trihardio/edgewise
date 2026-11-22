"""OHLCV loading for every market, with a local cache.

Symbols (TradingView style):
  IDX:BBRI            → yfinance BBRI.JK
  NASDAQ:NVDA, NYSE:X, AMEX:X, US:X → yfinance
  BINANCE:BTCUSDT, BYBIT:…, OKX:…, COINBASE:… → ccxt
  CSV:path/to/file.csv → local file (columns: time, open, high, low, close, volume)
  SYNTH:demo          → synthetic data (offline demos and tests)

All frames: UTC DatetimeIndex, columns open/high/low/close/volume (lowercase).
"""

from __future__ import annotations

import hashlib
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
CACHE = ROOT / "data" / "cache"
US_EXCHANGES = {"NASDAQ", "NYSE", "AMEX", "ARCA", "BATS", "US"}
CEX = {"BINANCE": "binance", "BYBIT": "bybit", "OKX": "okx", "COINBASE": "coinbase", "KRAKEN": "kraken"}
QUOTES = ("USDT", "USDC", "FDUSD", "BUSD", "USD", "BTC", "ETH")
YF_INTERVAL = {"1m": "1m", "5m": "5m", "15m": "15m", "30m": "30m", "1h": "60m", "60m": "60m",
               "1d": "1d", "d": "1d", "1w": "1wk", "w": "1wk"}
RESAMPLE = {"2h": ("1h", "2h"), "4h": ("1h", "4h"), "8h": ("1h", "8h"), "12h": ("1h", "12h")}


class DataError(RuntimeError):
    pass


def load_ohlcv(symbol: str, timeframe: str, start: str | None = None, end: str | None = None,
               use_cache: bool = True) -> pd.DataFrame:
    tf = timeframe.lower()
    prefix, _, ticker = symbol.partition(":") if ":" in symbol else ("", "", symbol)
    prefix = prefix.upper()
    if prefix == "SYNTH":
        return synthetic(ticker or "demo", tf, start=start)
    if prefix == "CSV":
        return _clean(pd.read_csv(ROOT / ticker if not Path(ticker).is_absolute() else ticker))

    key = hashlib.md5(f"{symbol}|{tf}|{start}|{end}".encode()).hexdigest()[:12]
    cache_file = CACHE / f"{symbol.replace(':', '-').replace('/', '')}_{tf}_{key}.csv"
    if use_cache and cache_file.exists() and end:  # only cache closed historical windows
        return _clean(pd.read_csv(cache_file))

    if prefix == "IDX":
        df = _yfinance(f"{ticker}.JK", tf, start, end)
    elif prefix in US_EXCHANGES or prefix == "":
        df = _yfinance(ticker, tf, start, end)
    elif prefix in CEX:
        df = _ccxt(CEX[prefix], _ccxt_pair(ticker), tf, start, end)
    else:
        raise DataError(f"unknown symbol prefix '{prefix}' in {symbol}")
    if use_cache and end:
        CACHE.mkdir(parents=True, exist_ok=True)
        df.reset_index().to_csv(cache_file, index=False)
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


def _yfinance(ticker: str, tf: str, start: str | None, end: str | None) -> pd.DataFrame:
    try:
        import yfinance as yf
    except ImportError as e:
        raise DataError("yfinance not installed: run `make setup`") from e
    base_tf, rule = RESAMPLE.get(tf, (tf, None))
    interval = YF_INTERVAL.get(base_tf)
    if interval is None:
        raise DataError(f"timeframe '{tf}' not supported for stocks (use 1m..1h, 2h/4h/8h/12h, 1d, 1w)")
    df = yf.download(ticker, start=start, end=end, interval=interval, auto_adjust=True,
                     progress=False, multi_level_index=False)
    if df is None or df.empty:
        raise DataError(f"no data from yfinance for {ticker} {tf}. Note: intraday history is limited "
                        "(≈60 days below 1h, ≈730 days for 1h)")
    df = _clean(df)
    return _resample(df, rule) if rule else df


def _ccxt(exchange: str, pair: str, tf: str, start: str | None, end: str | None) -> pd.DataFrame:
    try:
        import ccxt
    except ImportError as e:
        raise DataError("ccxt not installed: run `make setup`") from e
    ex = getattr(ccxt, exchange)({"enableRateLimit": True})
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


def _resample(df: pd.DataFrame, rule: str) -> pd.DataFrame:
    agg = {"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum"}
    return df.resample(rule, label="left", closed="left").agg(agg).dropna()


def synthetic(name: str = "demo", tf: str = "4h", n: int = 3000, start: str | None = None,
              seed: int | None = None) -> pd.DataFrame:
    """Regime-switching random walk with trends, chop and volatility clusters. Offline only."""
    seed = seed if seed is not None else int(hashlib.md5(name.encode()).hexdigest()[:8], 16) % 2**32
    rng = np.random.default_rng(seed)
    freq = {"1h": "1h", "4h": "4h", "1d": "1D", "15m": "15min"}.get(tf, "4h")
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
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")
