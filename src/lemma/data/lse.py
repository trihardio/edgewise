"""LSE Data (London Strategic Edge, the `lse-data` 3.0.3 client) as Lemma's live-data source and a bot tool.

Free plan, with a key in LSE_API_KEY (the environment, else `.env`). Without a key nothing here needs it: `available()`
is False, `bars()` reads what `load_ohlcv` reads, the tool functions answer {"error": ...} and the live relay
(api/live.py) says it is off. Backtests never come through here: `data/market.py` is unchanged.

Free-plan limits kept on our side: 60 calls a minute (every HTTP call the client makes is counted, retries included, over
every Lemma process on this machine: the app and a job share one key), one read at a time in each process (the plan
allows one download at a time), small reads as in-memory rows (`candles`, never `export`), each answer cached for a minute (macro for an hour). LSE has no IDX. The data is for personal use: LSE's
terms forbid redistributing it (vault: [[LSE Data]]).
"""

from __future__ import annotations

import json
import logging
import os
import re
import threading
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pandas as pd
from dotenv import dotenv_values

from lemma.core import fcntl_compat as fcntl  # Windows too (D-203)
from lemma.data.market import CACHE, CEX, US_EXCHANGES, _clean, _tag, load_ohlcv

try:
    import lse as _pkg
    from lse import LSEError
except ImportError:  # the package is a dependency (pyproject `data`); a broken install reads as "off"
    _pkg = None

    class LSEError(Exception):  # type: ignore[no-redef]
        def __init__(self, status: int, message: str, code: str = "request-failed") -> None:
            self.status, self.message, self.code = status, message, code
            super().__init__(f"[{status}] {message}")

ROOT = Path(__file__).resolve().parents[3]
LOG = logging.getLogger(__name__)
SOURCE = "LSE Data"
CALLS_PER_MINUTE = 60  # the free plan's figure (docs/api.md "Calls a minute")
HTTP_TIMEOUT = 20.0  # seconds per HTTP call; the client's row reads would otherwise wait up to 600 s
BUSY_WAIT = 15.0  # seconds a caller waits for the one read in flight before falling back
TTL, MACRO_TTL = 60, 3600
MISS_TTL = 86_400  # a symbol LSE did not list is looked up again after a day
CALLS_FILE = CACHE / "lse-calls.json"  # when each call of the last minute was made, shared by every process
SYMBOLS_FILE = CACHE / "lse-symbols.json"  # runtime answers for futures and indices (data/cache is git-ignored)
# LSE candle timeframes Lemma uses; 2h, 3h and the rest stay with load_ohlcv. Seconds (gamma scalping's session) have
# no load_ohlcv fallback, so a caller asking for them must handle the failure itself (quant/gamma.fine_session does).
TIMEFRAMES = {"1s", "5s", "15s", "30s", "1m", "3m", "5m", "15m", "30m", "1h", "4h", "1d", "1w"}
FX_PREFIXES = {"FX", "OANDA"}
FUTURES_PREFIXES = {"COMEX", "NYMEX", "CBOT", "ICEUS", "CME"}
INDEX_PREFIXES = {"TVC"}
CEX_NAMES = {"binance": "Binance", "bybit": "Bybit", "okx": "OKX", "coinbase": "Coinbase", "kraken": "Kraken"}


class LseUnavailable(RuntimeError):
    """No LSE_API_KEY, or the lse package cannot be imported."""


# ── key and client ───────────────────────────────────────────────
def _key() -> str | None:
    """LSE_API_KEY from the environment, else from .env (python-dotenv, so quotes and comments are read right)."""
    key = os.environ.get("LSE_API_KEY")
    if not key and (ROOT / ".env").exists():
        key = dotenv_values(ROOT / ".env").get("LSE_API_KEY")
    return (key or "").strip() or None


def available() -> bool:
    return _pkg is not None and _key() is not None


def off_reason() -> str:
    if _pkg is None:
        return "the lse-data package is not installed (make setup)"
    return "" if _key() else "LSE_API_KEY not set"


def _safe(e: BaseException) -> str:
    """An error as text for logs and screens, with the key blanked should a message ever carry it."""
    text, key = str(e)[:300], _key()
    return text.replace(key, "***") if key else text


_one = threading.Lock()  # one LSE read at a time


def _take_call() -> None:
    """Counts one HTTP call against the free plan's 60 a minute; past it, refuses instead of letting LSE answer 429.
    The count is a file under a lock that the system releases when its process ends, however it ends."""
    CALLS_FILE.parent.mkdir(parents=True, exist_ok=True)
    with CALLS_FILE.open("a+", encoding="utf-8") as f:
        fcntl.flock(f, fcntl.LOCK_EX)  # released when the file closes
        f.seek(0)
        now = time.time()
        try:  # a stamp from the future (the clock was set back) must not block for longer than a minute
            calls = [t for t in json.loads(f.read() or "[]") if 0 <= now - t < 60]
        except (ValueError, TypeError):  # half written by a process that died
            calls = []
        if len(calls) >= CALLS_PER_MINUTE:
            wait = 60 - (now - calls[0])
            raise LSEError(429, f"Lemma's limit of {CALLS_PER_MINUTE} LSE calls a minute (the free plan's) is used; "
                                f"free again in {wait:.0f} s", "local-limit")
        f.seek(0)
        f.truncate()
        f.write(json.dumps([*calls, now]))


_client: tuple[str, Any] | None = None
_client_lock = threading.Lock()


def _make(key: str) -> Any:
    class Limited(_pkg.LSE):  # every HTTP call of the client goes through _open (lse/data3.py)
        def _open(self, url: str, headers: dict | None = None, timeout: float | None = None) -> Any:
            _take_call()
            return super()._open(url, headers, min(timeout or HTTP_TIMEOUT, HTTP_TIMEOUT))

    # wait_for_limit=False: a 429 is raised, not slept on for up to two minutes inside a request thread
    return Limited(api_key=key, timeout=HTTP_TIMEOUT, retries=1, poll_seconds=2, wait_for_limit=False)


def client() -> Any:
    """The shared history client (cached; made again when the key changes). Raises LseUnavailable without a key."""
    global _client
    key = _key()
    if _pkg is None or not key:
        raise LseUnavailable(off_reason())
    with _client_lock:
        if _client is None or _client[0] != key:
            _client = (key, _make(key))
        return _client[1]


def stream_client() -> Any:
    """A fresh client for the live relay's socket (its own state, apart from the history client's)."""
    key = _key()
    if _pkg is None or not key:
        raise LseUnavailable(off_reason())
    return _pkg.LSE(api_key=key)


_cache: dict[Any, tuple[float, Any]] = {}
_cache_lock = threading.Lock()


def _cached(key: Any, ttl: float, fetch: Callable[[], Any]) -> Any:
    """A TTL cache in front of one-at-a-time reads. A caller waits at most BUSY_WAIT for the read in flight."""
    with _cache_lock:
        hit = _cache.get(key)
        if hit and hit[0] > time.monotonic():
            return hit[1]
    if not _one.acquire(timeout=BUSY_WAIT):
        raise LSEError(429, "another LSE read is still running (the free plan allows one at a time)", "local-busy")
    try:
        value = fetch()
    finally:
        _one.release()
    with _cache_lock:
        _cache[key] = (time.monotonic() + ttl, value)
    return value


# ── symbols ──────────────────────────────────────────────────────
def _norm(s: str) -> str:
    return re.sub(r"[^A-Z0-9.]", "", s.upper())


def _load_symbols() -> dict[str, Any]:
    try:
        return json.loads(SYMBOLS_FILE.read_text())
    except (OSError, ValueError):
        return {}


def _save_symbol(symbol: str, found: tuple[str, str] | None) -> None:
    table = _load_symbols()
    table[symbol] = {"market": found[0] if found else None, "symbol": found[1] if found else None, "at": time.time()}
    SYMBOLS_FILE.parent.mkdir(parents=True, exist_ok=True)
    tmp = SYMBOLS_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(table, indent=1, sort_keys=True))
    tmp.replace(SYMBOLS_FILE)


def _search(market: str, root: str, spellings: set[str]) -> tuple[str, str] | None:
    """One catalogue search (/v3/pairs, one call): the row whose symbol is one of the spellings, else None."""
    page = _cached(("pairs", market, root), TTL, lambda: client().pair_page(market, q=root, limit=50))
    for row in page.get("pairs") or []:
        sym = str(row.get("symbol") or "")
        if _norm(sym) in spellings:
            return market, sym
    return None


def _resolve(symbol: str, prefix: str, ticker: str) -> tuple[str, str] | None:
    """Futures and indices: LSE's catalogue needs a key, so the spelling is looked up at runtime and kept in
    data/cache/lse-symbols.json. COMEX:GC1! (continuous front month) only matches a continuous contract in LSE's
    `futures` market (GC, GC1!, GC1); a spot row in `commodities` is a different instrument and is never used for it."""
    saved = _load_symbols().get(symbol)
    if saved and (saved.get("market") or time.time() - saved.get("at", 0) < MISS_TTL):
        return (saved["market"], saved["symbol"]) if saved.get("market") else None
    if not available():
        return None
    if prefix in FUTURES_PREFIXES:
        root = ticker.upper().removesuffix("1!")
        found = _search("futures", root, {root, root + "1!", root + "1"})
    else:
        found = _search("indices", ticker.upper(), {_norm(ticker)})
    _save_symbol(symbol, found)
    return found


def to_lse(symbol: str) -> tuple[str, str] | None:
    """A TradingView symbol as LSE's (market, symbol), or None when LSE has no such instrument (IDX, other venues,
    Binance perpetuals). Futures and indices need a key: without one they answer None."""
    prefix, _, ticker = symbol.partition(":")
    prefix = prefix.upper()
    if not ticker or not re.fullmatch(r"[\w./=^!-]+", ticker):
        return None
    if prefix in US_EXCHANGES:
        return "us_stocks", ticker.upper()
    if prefix in FX_PREFIXES and re.fullmatch(r"[A-Za-z]{6}", ticker):
        return "forex", f"{ticker[:3].upper()}_{ticker[3:].upper()}"
    if prefix == "BINANCE" and re.fullmatch(r"[A-Za-z0-9]+", ticker):  # spot only; `.P` perpetuals are not LSE's
        return "crypto", ticker.upper()
    if prefix in FUTURES_PREFIXES | INDEX_PREFIXES:
        try:
            return _resolve(symbol, prefix, ticker)
        except (LSEError, LseUnavailable) as e:
            LOG.warning("LSE Data could not look up %s: %s", symbol, _safe(e))
            return None
    return None


def stream_name(symbol: str) -> str | None:
    """The spelling the live socket is asked for. Forex goes as its pair name (EUR/USD, as the client's examples and
    0.x spelt it); the relay maps ticks back by letters and digits only, so EUR_USD or EURUSD in a tick still match.
    Crypto is left out: BINANCE: symbols stream straight from Binance in the browser."""
    found = to_lse(symbol)
    if not found or found[0] == "crypto":
        return None
    market, sym = found
    return sym.replace("_", "/") if market == "forex" else sym


# ── bars ─────────────────────────────────────────────────────────
def source_name(symbol: str) -> str:
    """Where load_ohlcv reads this symbol's bars, as the screen names it (its routing in data/market.py)."""
    prefix = symbol.partition(":")[0].upper() if ":" in symbol else ""
    if prefix == "SYNTH":
        return "Synthetic"
    if prefix == "CSV":
        return "CSV file"
    if prefix in CEX:
        return CEX_NAMES.get(CEX[prefix], CEX[prefix])
    return "Yahoo Finance"  # IDX, US, forex and commodity futures


def _lse_bars(found: tuple[str, str], symbol: str, tf: str, start: str | None, end: str | None,
              limit: int | None) -> pd.DataFrame:
    market, sym = found
    n = min(limit or 5000, 5000)  # one in-memory read; longer histories stay with load_ohlcv
    rows = _cached(("candles", market, sym, tf, start, end, n), TTL,
                   lambda: client().candles(sym, tf, start=start, end=end, limit=n, market=market))
    if not rows:
        raise LSEError(404, f"LSE Data returned no {tf} candles for {sym}", "empty")
    df = pd.DataFrame(rows)
    # a daily or weekly candle's `timestamp` is its first traded minute (AAPL 2026-10-01 reads 04:02, pre-market);
    # its `date` column is the session, which is how load_ohlcv stamps daily bars (00:00 UTC of the session date)
    when = df["date"] if tf in ("1d", "1w") and "date" in df else df["timestamp"]
    df = _clean(df.assign(time=when)[["time", "open", "high", "low", "close", "volume"]])
    df["volume"] = df["volume"].fillna(0)  # an empty cell (forex is priced from quotes) reads 0, as Yahoo's forex does
    return _tag(df, symbol)


def _reaches_today(tf: str, end: str | None) -> bool:
    """LSE stores a trading day only after it ends ("No stored data … a trading day is stored after it ends"), so an
    intraday read that runs into today comes back ending at the last stored day and looks current (D-170). Daily and
    weekly reads want closed sessions anyway."""
    if tf in ("1d", "1w"):
        return False
    if end is None:
        return True
    t = pd.Timestamp(end)
    t = t.tz_localize("UTC") if t.tzinfo is None else t.tz_convert("UTC")
    return t >= pd.Timestamp.now(tz="UTC").normalize()


def bars(symbol: str, tf: str, start: str | None = None, end: str | None = None,
         limit: int | None = None) -> tuple[pd.DataFrame, str]:
    """Bars in load_ohlcv's shape (UTC index `time`; open, high, low, close, volume) and the source to show.
    LSE Data first when a key is set and LSE lists the symbol and timeframe; on any refusal or failure the reason is
    logged (never the key) and load_ohlcv answers. Note: LSE adjusts for splits only, Yahoo also for dividends, and
    LSE's US intraday candles may include extended hours, which Yahoo's do not."""
    found = to_lse(symbol) if tf in TIMEFRAMES and available() and not _reaches_today(tf, end) else None
    if found:
        try:
            return _lse_bars(found, symbol, tf, start, end, limit), SOURCE
        except (LSEError, LseUnavailable, KeyError, ValueError) as e:
            LOG.warning("LSE Data bars for %s %s failed, using %s: %s", symbol, tf, source_name(symbol), _safe(e))
    df = load_ohlcv(symbol, tf, start, end)
    return (df.tail(limit) if limit else df), source_name(symbol)


def options_chain(underlying: str, max_dte: int | None = None, type: str | None = None) -> list[dict]:
    """LSE's US options chain: one row per contract with last trade, volume, premium, implied volatility and Greeks.
    `underlying` may be AAPL or NASDAQ:AAPL. Raises LseUnavailable without a key, LSEError on a refusal."""
    if not available():
        raise LseUnavailable(off_reason())
    u = underlying.partition(":")[2].upper() if ":" in underlying else underlying.upper()
    return _cached(("chain", u, max_dte, type), TTL, lambda: client().options(u, type=type, max_dte=max_dte))


# ── tools for bots (config/tools.yaml): a dict every time, {"error": ...} instead of raising ──
def _tool(build: Callable[[], dict]) -> dict:
    if not available():
        return {"error": f"LSE Data is off: {off_reason()}. Get a free key at https://londonstrategicedge.com/data "
                         "and put LSE_API_KEY=... in .env"}
    try:
        return {"source": SOURCE, **build()}
    except Exception as e:  # noqa: BLE001 - a tool answers with the reason, it never raises into the bot
        return {"error": _safe(e)}


def lse_candles(symbol: str, timeframe: str = "1d", start: str | None = None, end: str | None = None,
                limit: int = 200) -> dict:
    """OHLCV candles from LSE Data only (no fallback: use data.ohlcv for that)."""
    def build() -> dict:
        found = to_lse(symbol)
        if not found:
            raise LseUnavailable(f"LSE Data has no instrument for {symbol} (no IDX; other venues are not mapped)")
        if timeframe not in TIMEFRAMES:
            raise ValueError(f"timeframe {timeframe} is not one of {sorted(TIMEFRAMES)}")
        df = _lse_bars(found, symbol, timeframe, start, end, limit)
        return {"symbol": symbol, "lse": f"{found[0]}:{found[1]}", "timeframe": timeframe,
                "bars": [{"t": t.isoformat(), "o": o, "h": h, "l": lo, "c": c, "v": v}
                         for t, o, h, lo, c, v in df[["open", "high", "low", "close", "volume"]].itertuples()]}
    return _tool(build)


def lse_options_chain(underlying: str, max_dte: int | None = 60, type: str | None = None,
                      limit: int = 100) -> dict:
    """The US options chain with IV and Greeks; the `limit` most traded contracts, plus the chain's size."""
    def build() -> dict:
        rows = options_chain(underlying, max_dte=max_dte, type=type)
        top = sorted(rows, key=lambda r: -(r.get("volume") or 0))[:limit]
        return {"underlying": underlying, "contracts": len(rows), "rows": top}
    return _tool(build)


def lse_options_flow(underlying: str | None = None, min_premium: float | None = None, max_dte: int | None = None,
                     start: str | None = None, end: str | None = None, limit: int = 100) -> dict:
    """Prints of the US options tape, newest first, with premium, venue and Greeks (today by default, UTC). On a
    weekend or before the open today is empty: start/end (YYYY-MM-DD) ask for a past session."""
    def build() -> dict:
        u = (underlying.partition(":")[2] if underlying and ":" in underlying else underlying or "").upper() or None
        rows = _cached(("flow", u, min_premium, max_dte, start, end, limit), TTL,
                       lambda: client().options_flow(u, min_premium=min_premium, max_dte=max_dte, start=start,
                                                     end=end, limit=limit))
        return {"underlying": u, "rows": rows}
    return _tool(build)


def lse_series(symbol: str, start: str | None = None, end: str | None = None, limit: int = 500) -> dict:
    """One macro series as (date, value) rows: a yield tenor (US10Y) or an observation code (US.core_inflation_rate)."""
    def build() -> dict:
        rows = _cached(("series", symbol, start, end), MACRO_TTL, lambda: client().series(symbol, start=start, end=end))
        return {"symbol": symbol, "rows": rows[-limit:]}
    return _tool(build)


def lse_economic_calendar(region: str | None = None, event: str | None = None, start: str | None = None,
                          end: str | None = None, limit: int = 200) -> dict:
    """Macro events (CPI, NFP, rate decisions, GDP) with forecast and actual, from LSE's reference data. Without dates it
    reads from today (UTC) on: LSE sorts oldest first, so an open window came back as December 2016 (D-170)."""
    if start is None and end is None:
        start = pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d")

    def build() -> dict:
        rows = _cached(("calendar", region, event, start, end), MACRO_TTL,
                       lambda: client().economic_calendar(region, event=event, start=start, end=end))
        return {"region": region, "rows": rows[:limit]}
    return _tool(build)


TOOLS = {"candles": lse_candles, "options-chain": lse_options_chain, "options-flow": lse_options_flow,
         "series": lse_series, "calendar": lse_economic_calendar}


def main(argv: list[str] | None = None) -> int:
    """`lse <tool> key=value …` → JSON on stdout, for a cli.py subcommand (bots run `python -m lemma …` only)."""
    import sys
    args = sys.argv[1:] if argv is None else argv
    if not args or args[0] not in TOOLS:
        print(json.dumps({"error": f"use one of {sorted(TOOLS)} with key=value arguments"}))
        return 2
    kwargs = dict(a.split("=", 1) for a in args[1:] if "=" in a)
    for k in ("limit", "max_dte"):
        if k in kwargs:
            kwargs[k] = int(kwargs[k])
    if "min_premium" in kwargs:
        kwargs["min_premium"] = float(kwargs["min_premium"])
    print(json.dumps(TOOLS[args[0]](**kwargs), default=str))
    return 0
