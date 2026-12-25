"""Terminal API for the UI. Contract: docs/api.md. No route places an order.

Routes are plain `def`: FastAPI runs them in its threadpool, so blocking data calls are fine.
"""

import contextlib
import faulthandler
import importlib.util
import json
import logging
import re
import signal
import subprocess
import sys
import threading
import time
import uuid
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from contextlib import suppress
from datetime import UTC, datetime, timedelta
from functools import partial
from pathlib import Path
from typing import Annotated, Any, Literal
from urllib.parse import urlparse

import numpy as np
import pandas as pd
import yaml
from anyio import to_thread
from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from lemma import events as market_events
from lemma import top_alerts
from lemma.backtest import batch as batch_runner
from lemma.backtest import engine, grade, montecarlo, service
from lemma.backtest import improve as improver
from lemma.brief import build as brief_build
from lemma.brief import crypto as crypto_brief
from lemma.brief import daily as brief_daily
from lemma.core import agent_files, claude_cli, memo, run_log, usage, voice
from lemma.core.jsonsafe import sanitize
from lemma.core.registry import Registry
from lemma.data import do_not_hold, heatmap, movers, news, snapshot, symbol_details, symbols
from lemma.data import liquidations as liq
from lemma.data.binance_budget import Busy
from lemma.data.instruments import MARKET_OF_PREFIX
from lemma.data.market import CEX, US_EXCHANGES, DataError, SourceDown, load_ohlcv
from lemma.data.onchain import feed as onchain_feed
from lemma.forwardtest import books as paper_books
from lemma.forwardtest import bot as forward_bot
from lemma.forwardtest import brief as forward_brief
from lemma.forwardtest import broker as paper_broker
from lemma.forwardtest import hand as paper_hand
from lemma.forwardtest import setups as paper_setups
from lemma.portfolio import risk, spoken
from lemma.quant import arb as q_arb
from lemma.quant import calendar as q_calendar
from lemma.quant import cot as q_cot
from lemma.quant import countries as q_countries
from lemma.quant import data as q_data
from lemma.quant import diagnostics as q_diag
from lemma.quant import gex as q_gex
from lemma.quant import macro as q_macro
from lemma.quant import range as q_range
from lemma.quant import rates as q_rates
from lemma.quant import risk as q_risk
from lemma.quant import sentiment as q_sent
from lemma.quant import stats as q_stats
from lemma.quant import stochastic as q_stoch
from lemma.quant import vix as q_vix
from lemma.quant import vol as q_vol
from lemma.research import pack as research_pack
from lemma.research import structure_map
from lemma.screener import ScreenerError
from lemma.screener import crypto as screener_crypto
from lemma.screener import scan as screener_scan
from lemma.screener import stocks as screener_stocks
from lemma.screener import today as screener_today_log
from lemma.screener import watch as setup_watch
from lemma.strategies import catalog, targets
from lemma.strategies.spec import load_spec, spec_params

ROOT = Path(__file__).resolve().parents[3]
UI_DIST = ROOT / "ui" / "dist"
# A stuck request (2026-12-04: one stock analysis took over 4 minutes here, 6 s in a fresh process): `make stacks`
# sends SIGUSR1 and every thread's stack is appended to this file. A file, because the Mac app keeps 1,500 chars of stderr.
(ROOT / "data" / "cache").mkdir(parents=True, exist_ok=True)
STACKS = open(ROOT / "data" / "cache" / "api-stacks.log", "a")  # noqa: SIM115 - faulthandler writes to it for the process's life
if hasattr(signal, "SIGUSR1"):  # not on Windows (D-203)
    faulthandler.register(signal.SIGUSR1, file=STACKS, all_threads=True)
# the chart's intervals, TradingView's row (Rassam, 2026-11-27): 1m 3m 5m 15m 30m 1h 2h 3h 4h D W
TIMEFRAMES = {"1m": 60, "3m": 180, "5m": 300, "15m": 900, "30m": 1_800, "1h": 3_600, "2h": 7_200, "3h": 10_800,
              "4h": 14_400, "1d": 86_400, "1w": 604_800}
# yfinance only serves this much intraday history, whatever start we ask for. 1m: the last 30 days, at most 8 days
# per request, so stocks get the last 7 days of 1m and 3m bars (3m is built from 1m) and no older pages.
YF_MAX_DAYS = {"1m": 7, "3m": 7, "5m": 59, "15m": 59, "30m": 59, "1h": 729, "2h": 729, "3h": 729, "4h": 729}
SYMBOL_RE = re.compile(r"[A-Za-z0-9]+:[\w./=^!-]+")  # \w: Binance lists coins with Chinese names (哈基米USDT)
DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")
TF_RE = re.compile(r"\d{1,3}[mhdw]")
CANDLES_TTL, QUOTES_TTL, MAX_QUOTE_SYMBOLS = 30, 60, 50
SPARK_TTL = 300  # the line moves slowly; 15m bars
NO_BARS = pd.DataFrame(columns=["open", "high", "low", "close", "volume"])

app = FastAPI(title="Lemma")
# Local-only API. A web page that rebinds its own domain to 127.0.0.1 (DNS rebinding) is "same origin" to the browser
# and could start paid bot runs or rewrite agent prompts, so only localhost Host headers are served ("testserver" is
# FastAPI's TestClient), and a state-changing request carrying a foreign Origin is refused (SECURITY.md).
LOCAL_HOSTS = {"127.0.0.1", "localhost", "testserver"}
app.add_middleware(TrustedHostMiddleware, allowed_hosts=sorted(LOCAL_HOSTS))


@app.middleware("http")
async def _local_origin_only(request: Request, call_next: Any) -> Any:
    origin = request.headers.get("origin")
    if request.method not in ("GET", "HEAD", "OPTIONS") and origin and urlparse(origin).hostname not in LOCAL_HOSTS:
        return JSONResponse({"detail": "Cross-origin requests are refused."}, status_code=403)
    return await call_next(request)



# ── errors ───────────────────────────────────────────────────
@app.exception_handler(RequestValidationError)
def _bad_request(_: Request, exc: RequestValidationError) -> JSONResponse:
    e = exc.errors()[0]
    where = ".".join(str(p) for p in e["loc"] if p not in ("body", "query", "path"))
    return JSONResponse({"detail": f"Invalid {where or 'request'}: {e['msg']}."}, status_code=422)


@app.exception_handler(Exception)
def _unexpected(_: Request, exc: Exception) -> JSONResponse:
    return JSONResponse({"detail": f"The server hit an unexpected {type(exc).__name__}. "
                                   "Check the API log and try again."}, status_code=500)


# ── small helpers ────────────────────────────────────────────
_cache: dict[Any, tuple[float, Any, float]] = {}  # key: (loaded at, the answer, seconds it is good for)
_cache_lock = threading.Lock()
# one load per key at a time: a second asker waits for the first one's answer, or gets its error
_loading: dict[Any, tuple[threading.RLock, list[Exception]]] = {}


def _cached(key: Any, ttl: float, fn: Callable[[], Any]) -> Any:
    """In-process TTL cache. Errors are not cached."""

    def held() -> tuple[float, Any, float] | None:
        with _cache_lock:
            hit = _cache.get(key)
        return hit if hit and time.monotonic() - hit[0] < ttl else None

    if hit := held():
        return hit[1]
    with _cache_lock:
        load = _loading.setdefault(key, (threading.RLock(), []))
    gate, failed = load
    try:
        with gate:
            if hit := held():
                return hit[1]
            if failed:  # asking a dead source again in turn would cost each one in the queue a timeout more than the last
                raise failed[0]
            try:
                value = fn()
            except Exception as e:
                failed.append(e)
                raise
            with _cache_lock:
                if len(_cache) >= 256:  # the half that runs out first goes: chart bars must not push out the day-long answers
                    for k in sorted(_cache, key=lambda k: _cache[k][0] + _cache[k][2])[:128]:
                        del _cache[k]
                _cache[key] = (time.monotonic(), value, ttl)
            return value
    finally:
        with _cache_lock:
            if _loading.get(key) is load:
                del _loading[key]


def _yaml(name: str) -> dict[str, Any]:
    return yaml.safe_load((ROOT / "config" / f"{name}.yaml").read_text(encoding="utf-8")) or {}


def _source(symbol: str) -> str:
    """Where the bars come from. Refuses anything the loader would read as a file or not know."""
    prefix = symbol.partition(":")[0].upper()
    if SYMBOL_RE.fullmatch(symbol):
        if prefix == "SYNTH":
            return "synthetic"
        if prefix in CEX:
            return CEX[prefix]
        if prefix == "IDX" or prefix in US_EXCHANGES or prefix in MARKET_OF_PREFIX:
            return "yfinance"
    raise HTTPException(422, f"Unsupported symbol '{symbol[:40]}'. Use a prefix such as IDX:BBRI, "
                             "US:SPY, NASDAQ:AAPL, BINANCE:BTCUSDT or SYNTH:demo.")


def _load(symbol: str, tf: str, start: str | None, end: str | None = None):
    try:
        return load_ohlcv(symbol, tf, start, end)
    except Exception as e:  # providers raise DataError, ccxt and network errors
        raise _provider_error(symbol, tf, e) from e


def _provider_error(symbol: str, tf: str, e: Exception) -> HTTPException:
    if isinstance(e, Busy):  # nothing is wrong with the symbol
        return HTTPException(503, f"{e}. This screen tries again on its own.")
    return HTTPException(502, f"Could not load {tf} data for {symbol}: {str(e)[:200]}. "
                              "Check the symbol or try again in a minute.")


def _start_for(symbol: str, tf: str, bars: int, before: datetime | None = None) -> str | None:
    """Earliest date to request so `bars` bars exist before `before` (default now) despite weekends and hours."""
    prefix = symbol.partition(":")[0].upper()
    if prefix == "SYNTH":
        return None  # the synthetic series has a fixed start
    crypto = prefix in CEX
    margin = 1.1 if crypto else 6 if tf in YF_MAX_DAYS else 1.6 if tf == "1d" else 1.2
    now = datetime.now(UTC)
    start = (before or now) - timedelta(days=bars * TIMEFRAMES[tf] * margin / 86_400 + 3)
    if not crypto and tf in YF_MAX_DAYS:
        # a day inside the limit: the date string drops the hour and yfinance reads it as midnight in the
        # exchange's zone (Jakarta is UTC+7), which can sit up to ~1.1 days before `start`; past the limit it
        # refuses the whole request
        start = max(start, now - timedelta(days=YF_MAX_DAYS[tf] - 1))
    return start.strftime("%Y-%m-%d")


def _older(symbol: str, tf: str, bars: int, before: datetime) -> pd.DataFrame:
    """The `bars` bars before `before`. Empty when the provider has nothing that far back."""
    start = _start_for(symbol, tf, bars, before)
    if start and before.strftime("%Y-%m-%d") < start:  # past yfinance's intraday limit
        return NO_BARS
    # whole past days only, so the loader's disk cache never stores a day still trading
    end = min(before + timedelta(days=1), datetime.now(UTC)).strftime("%Y-%m-%d")
    try:
        df = load_ohlcv(symbol, tf, start, end)
    except DataError:  # empty window: before the listing, or past the provider's history
        return NO_BARS
    except Exception as e:
        raise _provider_error(symbol, tf, e) from e
    return df[df.index < pd.Timestamp(before)].tail(bars)


# ── routes: basics ───────────────────────────────────────────
@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


def _watchlist(markets: dict[str, Any]) -> list[dict[str, str]]:
    """config/markets.yaml watchlists as symbols. An entry is a bare ticker (prefixed IDX:, US: or BINANCE: by its
    list) or already carries its venue, e.g. BYBIT:ETHUSDT.P for a perpetual."""
    wl = markets.get("watchlists") or {}
    out = []
    for market, prefix in (("idx", "IDX"), ("us", "US"), ("crypto", "BINANCE"), ("forex", "FX"),
                           ("commodity", "COMEX")):
        for t in wl.get(market) or []:
            venue, _, ticker = str(t).replace("/", "").rpartition(":")
            out.append({"symbol": f"{venue or prefix}:{ticker}", "market": market, "ticker": ticker})
    return out


@app.get("/api/meta")
def meta() -> JSONResponse:
    settings, markets, limits = _yaml("settings"), _yaml("markets"), _yaml("risk")
    watchlist = _watchlist(markets)
    return JSONResponse(sanitize({
        "name": settings["app"]["name"],
        "display_timezone": settings["app"]["display_timezone"],
        "base_currency": settings["app"]["base_currency"],
        "execution": {"mode": settings["execution"]["mode"],
                      "live_enabled": settings["execution"]["live_enabled"]},
        "timeframes": list(TIMEFRAMES),
        "watchlist": watchlist,
        "markets": {k: {"name": markets[k].get("name", k.title()), "tz": markets[k]["tz"],
                        "currency": markets[k].get("currency") or markets[k].get("quote_currency"),
                        "lot_size": markets[k].get("lot_size", 0)} for k in ("idx", "us", "crypto", "forex", "commodity")},
        "risk": {"account": limits["account"], "position": limits["position"]},
        "gates": limits.get("backtest_gates", {})}))


@app.get("/api/candles")
def candles(symbol: str, tf: str = "4h", bars: int = Query(500, ge=50, le=2000),
            end: int | None = Query(None, ge=0)) -> JSONResponse:
    """The last `bars` bars, or with `end` (unix seconds, exclusive) the `bars` bars before it, for scrolling back."""
    source = _source(symbol)
    if tf not in TIMEFRAMES:
        raise HTTPException(422, f"Timeframe must be one of {', '.join(TIMEFRAMES)}.")

    def fetch() -> dict[str, Any]:
        df = (_load(symbol, tf, _start_for(symbol, tf, bars)).tail(bars) if end is None
              else _older(symbol, tf, bars, datetime.fromtimestamp(end, UTC)))
        rows = zip(df.index, df["open"], df["high"], df["low"], df["close"], df["volume"])
        return sanitize({"symbol": symbol, "tf": tf, "source": source,
                         "candles": [{"t": t, "o": o, "h": h, "l": lo, "c": c, "v": v}
                                     for t, o, h, lo, c, v in rows]})

    return JSONResponse(_cached(("candles", symbol, tf, bars, end), CANDLES_TTL, fetch))


@app.get("/api/structure-map")
def structure_map_route(symbol: str, tf: str = "1d", bars: int = Query(1000, ge=60, le=5000)) -> JSONResponse:
    """The last `bars` bars with the drawings a chartist would add (research/structure_map.py): swings and breaks of
    structure, trend lines, support and resistance zones, Fibonacci, open gaps, and MA20/50/200. One call returns the
    bars and the drawings, so the two always line up. Read-only; nothing goes to TradingView."""
    source = _source(symbol)
    if tf not in TIMEFRAMES:
        raise HTTPException(422, f"Timeframe must be one of {', '.join(TIMEFRAMES)}.")

    def fetch() -> dict[str, Any]:
        df = _load(symbol, tf, _start_for(symbol, tf, bars + max(structure_map.MA)))
        if len(df) < 60:
            raise HTTPException(422, f"{symbol} has {len(df)} {tf} bars; the structure map needs at least 60.")
        d = df.dropna(subset=["open", "high", "low", "close"]).tail(bars)
        rows = zip(d.index, d["open"], d["high"], d["low"], d["close"], d["volume"])
        return sanitize({"symbol": symbol, "tf": tf, "source": source,
                         "candles": [{"t": t, "o": o, "h": h, "l": lo, "c": c, "v": v} for t, o, h, lo, c, v in rows],
                         **structure_map.compute(df, bars)})

    return JSONResponse(_cached(("structure-map", symbol, tf, bars), CANDLES_TTL, fetch))


NO_QUOTE = {"last": None, "prev_close": None, "change": None, "change_pct": None, "t": None}


def _quote(symbol: str) -> dict[str, Any]:
    def fetch() -> dict[str, Any]:
        _source(symbol)
        close = pd.Series(dtype=float)
        for days in (15, 400):  # a stock that has not traded for weeks still has a last price
            start = None if symbol.upper().startswith("SYNTH:") else \
                (datetime.now(UTC) - timedelta(days=days)).strftime("%Y-%m-%d")
            try:
                close = load_ohlcv(symbol, "1d", start)["close"].dropna()
            except SourceDown as e:
                raise _provider_error(symbol, "1d", e) from e
            except DataError:  # the source has no bar in this span
                continue
            except Exception as e:
                raise _provider_error(symbol, "1d", e) from e
            if len(close):
                break
        if not len(close):  # an answer, not a failure: kept like any quote, so a halted stock is not asked for every few seconds
            return {**NO_QUOTE, "symbol": symbol, "error": f"No price for {symbol} in the last 400 days. It may be suspended or delisted, or the symbol is wrong."}
        last = float(close.iloc[-1])
        prev = float(close.iloc[-2]) if len(close) > 1 else None
        change = last - prev if prev is not None else None
        return sanitize({"symbol": symbol, "last": last, "prev_close": prev, "change": change,
                         "change_pct": round(100 * change / prev, 4) if prev else None,
                         "t": close.index[-1], "fetched": int(time.time()), "error": None})

    try:
        return _cached(("quote", symbol), QUOTES_TTL, fetch)
    except Exception as e:  # noqa: BLE001 — one bad symbol must not fail the rest
        return {**NO_QUOTE, "symbol": symbol, "error": str(getattr(e, "detail", e))[:300]}


@app.get("/api/quotes")
def quotes(symbols: str) -> JSONResponse:
    syms = list(dict.fromkeys(s.strip() for s in symbols.split(",") if s.strip()))
    if not syms or len(syms) > MAX_QUOTE_SYMBOLS:
        raise HTTPException(422, f"Give between 1 and {MAX_QUOTE_SYMBOLS} comma-separated symbols.")
    with ThreadPoolExecutor(max_workers=min(8, len(syms))) as pool:
        return JSONResponse({"quotes": list(pool.map(_quote, syms))})


@app.get("/api/symbol-details")
def symbol_details_route(symbol: str = Query(..., min_length=3, max_length=40)) -> JSONResponse:
    """The Chart screen's symbol details panel: name, listing, key statistics, EPS history and profile links.
    Yahoo (stocks), CoinGecko's public API and the exchange through ccxt (crypto); cached inside the module (1 hour for
    company and coin data, 60 s for the exchange's volume, open interest and funding). A figure with no source is null."""
    _source(symbol)  # one place that refuses unknown prefixes and file-like names
    try:
        return JSONResponse(sanitize(symbol_details.build(symbol)))
    except DataError as e:
        raise HTTPException(404, str(e)[:300]) from e
    except Exception as e:
        raise HTTPException(502, f"Could not load details for {symbol}: {str(e)[:200]}.") from e


def _session_close(close: pd.Series, tz: str, min_bars: int = 8) -> list[float]:
    """Closes of the latest session (the last bar's calendar day in the market's own timezone). A day with too few
    bars, such as crypto just after midnight, falls back to the last 24 bars so the line still has a shape."""
    local = close.index.tz_convert(tz)
    day = close[local.date == local[-1].date()]
    return [float(v) for v in (day if len(day) >= min_bars else close.tail(24))]


def _spark(symbol: str) -> dict[str, Any]:
    def fetch() -> dict[str, Any]:
        _source(symbol)
        market = symbols.PREFIX_MARKET.get(symbol.split(":")[0].upper())
        tz = _yaml("markets")[market]["tz"] if market else "UTC"
        start = (datetime.now(UTC) - timedelta(days=5)).strftime("%Y-%m-%d")
        points = _session_close(_load(symbol, "15m", start)["close"], tz)
        return sanitize({"symbol": symbol, "points": points, "prev_close": _quote(symbol)["prev_close"], "error": None})

    try:
        return _cached(("spark", symbol), SPARK_TTL, fetch)
    except Exception as e:  # noqa: BLE001 — one bad symbol must not fail the rest
        return {"symbol": symbol, "points": [], "prev_close": None, "error": str(getattr(e, "detail", e))[:300]}


@app.get("/api/sparklines")
def sparklines(symbols: str) -> JSONResponse:
    """The small intraday line beside each watchlist row: 15m closes of the latest session, and the previous close."""
    syms = list(dict.fromkeys(s.strip() for s in symbols.split(",") if s.strip()))
    if not syms or len(syms) > MAX_QUOTE_SYMBOLS:
        raise HTTPException(422, f"Give between 1 and {MAX_QUOTE_SYMBOLS} comma-separated symbols.")
    with ThreadPoolExecutor(max_workers=min(8, len(syms))) as pool:
        return JSONResponse({"sparks": list(pool.map(_spark, syms))})


TV_DIR = ROOT / "config" / "tradingview"
_tv_cache: dict[str, Any] = {"key": None, "data": None}


def _tv_export() -> dict[str, Any]:
    """The newest config/tradingview/drawings-*.json that holds per-symbol drawings (the one-off copy from TradingView)."""
    for path in sorted(TV_DIR.glob("drawings-*.json"), reverse=True):
        key = (path.name, path.stat().st_mtime_ns)
        if _tv_cache["key"] == key:
            return _tv_cache["data"]
        with suppress(ValueError, OSError):
            data = json.loads(path.read_text())
            if isinstance(data.get("symbols"), dict):
                _tv_cache.update(key=key, data=data)
                return data
    return {"symbols": {}}


@app.get("/api/tv-drawings")
def tv_drawings(symbol: str) -> JSONResponse:
    """Drawings Rassam made in TradingView for this symbol, as exported (raw points: unix time and price)."""
    data = _tv_export()
    one = data["symbols"].get(symbol.upper()) or {}
    return JSONResponse({"symbol": symbol, "pulledAt": data.get("pulledAt"), "mintick": one.get("mintick"),
                         "shapes": one.get("shapes", [])})


# ── routes: strategies and backtests ─────────────────────────
def _strategy_files() -> tuple[tuple[str, int, int], ...]:
    """Fingerprint of everything the strategy list and the grades are read from."""
    from lemma.strategies import editor

    return memo.stamp((catalog.STRATEGIES, "**/*.yaml"), (catalog.NOTES, "*.md"), (service.API_RESULTS, "*.json"),
                      (batch_runner.BATCH_DIR, "*.json"), (editor.TRASH, "*"))


@app.get("/api/strategies")
def strategies() -> JSONResponse:
    # summary, vault note, versions, newest result
    return JSONResponse(memo.kept("strategies", _strategy_files(), lambda: sanitize({"strategies": catalog.catalog()})))


class BacktestIn(BaseModel):
    spec: str
    symbol: str | None = None
    tf: str | None = None
    start: str | None = None
    end: str | None = None
    oos: float = Field(0.3, gt=0, lt=1)


def _spec_path(raw: str) -> Path:
    """The spec file inside strategies/, or HTTP 400. The client controls this string."""
    base = (ROOT / "strategies").resolve()
    try:
        p = (ROOT / raw).resolve()  # an absolute `raw` replaces ROOT; the check below catches it
        ok = p.suffix == ".yaml" and not p.name.startswith("_") and p.is_file() \
            and p.is_relative_to(base)
    except (ValueError, OSError):
        ok = False
    if not ok:
        raise HTTPException(400, "spec must be an existing .yaml file inside strategies/ "
                                 "(for example strategies/examples/ema-pullback.yaml).")
    return p


@app.post("/api/backtests")
def run_backtest(body: BacktestIn) -> JSONResponse:
    path = _spec_path(body.spec)
    if body.symbol:
        _source(body.symbol)
    if body.tf and not TF_RE.fullmatch(body.tf):
        raise HTTPException(422, "tf must look like 15m, 1h, 4h, 1d or 1w.")
    for name in ("start", "end"):
        v = getattr(body, name)
        if v and not DATE_RE.fullmatch(v):
            raise HTTPException(422, f"{name} must be a date like 2024-01-31.")
    rel = path.relative_to(ROOT).as_posix()
    try:
        spec = load_spec(path)
        if not (body.symbol or spec.symbols):
            raise ValueError("it lists no symbols")
    except Exception as e:  # any parse problem is the strategy file's fault
        raise HTTPException(400, f"Could not read strategy {rel}: {e}. "
                                 "Fix the YAML (see docs/strategy-dsl.md) and try again.") from e
    if why := engine.perp_problem(body.symbol or spec.symbols[0]):
        raise HTTPException(422, why)
    try:
        symbol, df = service.load_data(spec, body.symbol, body.tf, body.start, body.end)
    except Exception as e:  # providers raise many error types
        raise _provider_error(body.symbol or spec.symbols[0], body.tf or spec.timeframe, e) from e
    try:
        out = service.run_backtest(spec, symbol, df, body.oos)
    except (ValueError, KeyError, TypeError) as e:  # ExprError is a ValueError
        raise HTTPException(400, f"Strategy '{spec.name}' could not run on {symbol}: {e}. "
                                 f"Check its rules and indicators in {rel}.") from e
    return JSONResponse(out["full"])


@app.get("/api/backtests")
def list_backtests() -> dict[str, Any]:
    return {"backtests": service.list_results()}


# Stocks batch (IDX or NASDAQ, from the symbols or universe 'lq45' / 'ndx100'). These sit before /api/backtests/{bt_id}, which would otherwise take "batch" as an id.
class BatchIn(BaseModel):
    spec: str
    mode: str = Field(pattern="^(swing|intraday|bagger)$")
    universe: str | None = None
    symbols: list[str] | None = Field(None, max_length=500)  # the 60-stock limit is checked after de-duplication
    start: str | None = None
    oos: float = Field(0.3, gt=0, lt=1)
    filter: str = Field("clean", pattern="^(clean|none)$")  # clean: skip junk bars and reviewed pumps (backtest/pumps.py)


@app.post("/api/backtests/batch")
def start_batch(body: BatchIn) -> dict[str, str]:
    path = _spec_path(body.spec)
    if body.start:
        try:
            if not DATE_RE.fullmatch(body.start):
                raise ValueError
            pd.Timestamp(body.start)
        except ValueError:
            raise HTTPException(422, "start must be a date like 2024-01-31.") from None
    rel = path.relative_to(ROOT).as_posix()
    try:
        spec = load_spec(path)
    except Exception as e:  # any parse problem is the strategy file's fault
        raise HTTPException(400, f"Could not read strategy {rel}: {e}. "
                                 "Fix the YAML (see docs/strategy-dsl.md) and try again.") from e
    try:
        universe, label = batch_runner.resolve_universe(body.universe, body.symbols)
        return {"job_id": batch_runner.start_job(spec, body.mode, universe, label, body.start, body.oos, body.filter)}
    except batch_runner.BatchInputError as e:
        raise HTTPException(400, str(e)) from e


@app.get("/api/backtests/batch")
def list_batches(spec: str | None = Query(None, max_length=300), limit: int = Query(200, ge=1, le=1000)) -> dict[str, Any]:
    """Batch history, newest first; `spec` keeps one strategy file's runs."""
    now = (limit, spec, memo.stamp((batch_runner.BATCH_DIR, "*.json")))
    return {"jobs": memo.kept("batches", now, lambda: batch_runner.list_jobs(limit, spec),
                              keep=lambda jobs: all(j["status"] != "running" for j in jobs))}


@app.get("/api/backtests/batch/{job_id}")
def get_batch(job_id: str) -> JSONResponse:
    job = batch_runner.get_job(job_id)
    if job is None:
        raise HTTPException(404, f"No batch job with id '{job_id[:80]}'. A job still running when the server "
                                 "restarted is lost.")
    job["targets"] = targets.evaluate(job.get("spec") or "", targets.measure_batch(job))
    return JSONResponse(sanitize(job))


def _batch_trades(job_id: str) -> tuple[dict[str, Any], dict[str, Any]]:
    job, data = batch_runner.get_job(job_id), batch_runner.get_trades(job_id)
    if job is None or data is None:
        raise HTTPException(404, f"No pooled trades for batch '{job_id[:80]}'. Jobs run before 2026-11-25 or still "
                                 "running have none: run it again.")
    return job, data


@app.get("/api/backtests/batch/{job_id}/trades")
def batch_trades(job_id: str) -> JSONResponse:
    """The batch's pooled out-of-sample trades in exit order (symbol, times, prices, net %, R, MFE/MAE in R) and the
    in-sample R values (`is_r`) for the "All trades" views."""
    data = _batch_trades(job_id)[1]
    return JSONResponse(sanitize({"trades": data["trades"], "is_r": data.get("is_r", [])}))


@app.get("/api/backtests/batch/{job_id}/monte-carlo")
def batch_monte_carlo(job_id: str, scope: str = Query("oos", pattern="^(oos|all)$"),
                      runs: int = Query(montecarlo.RUNS, ge=200, le=10_000),
                      model: str = Query("bootstrap", pattern="^(bootstrap|scenario|block)$"),
                      min_score: float = Query(0, ge=0, le=100),
                      seed: int = Query(montecarlo.SEED, ge=0, le=2**31 - 1)) -> JSONResponse:
    """The same bootstrap as a single backtest, over every stock's trades pooled (OOS, or IS + OOS). `model=scenario`
    is the refined simulation; `min_score` leaves out trades that matched fewer confluences (needs a batch run after
    the score was saved with each trade)."""
    job, data = _batch_trades(job_id)
    items = [(float(t["r"]), t.get("score")) for t in data["trades"] if isinstance(t.get("r"), int | float)]
    note = ""
    if scope == "all":
        if min_score > 0 and any(sc is not None for _, sc in items):  # in-sample trades carry no score to filter on
            note = "Strong-trades filter: the in-sample trades carry no score, so only out-of-sample trades are used. "
        else:
            items = [(float(x), None) for x in data.get("is_r", [])] + items
    st = (job.get("detail") or {}).get("stats") or {}
    # pooled average cost of one trade in R, measured as the drop in expectancy from 1x to 2x costs
    cost_r = _cost_r(_all_expectancy(st), st.get("x2_expectancy_r"))
    out = _monte_carlo(items, job["spec"], runs, model, min_score, seed, cost_r, note)
    out.update(scope=scope, synthetic=False)
    return JSONResponse(sanitize(out))


class TargetsIn(BaseModel):
    spec: str = Field(min_length=1, max_length=300)
    targets: list[dict[str, Any]] = Field(max_length=50)


@app.get("/api/strategies/targets")
def list_targets() -> dict[str, Any]:
    """Every strategy's target rules (config/targets.yaml) and the measures a target can use."""
    return {"targets": targets.load(), "metrics": targets.METRICS, "ops": list(targets.OPS)}


@app.put("/api/strategies/targets")
def put_targets(body: TargetsIn) -> dict[str, Any]:
    """Replace one strategy's targets; an empty list removes them. Other strategies' targets are kept as written."""
    try:
        return {"spec": body.spec, "targets": targets.save(body.spec, body.targets)}
    except ValueError as e:
        raise HTTPException(400, str(e)) from e


class SourceIn(BaseModel):
    spec: str = Field(min_length=1, max_length=300)
    text: str = Field(min_length=1, max_length=200_000)


@app.get("/api/strategies/source")
def strategy_source(spec: str = Query(..., min_length=1, max_length=300)) -> dict[str, Any]:
    """The strategy file's text, for the editor."""
    path = _spec_path(spec)
    return {"spec": path.relative_to(ROOT).as_posix(), "text": path.read_text(encoding="utf-8")}


@app.get("/api/strategies/explain")
def strategy_explain(spec: str = Query(..., min_length=1, max_length=300)) -> JSONResponse:
    """The strategy step by step, with each concept it uses: brief, sketch and a real-market example (no network)."""
    from lemma.strategies import explain

    path = _spec_path(spec)
    try:
        return JSONResponse(sanitize(explain.explain(path)))
    except yaml.YAMLError as e:
        raise HTTPException(400, f"Could not read {path.name}: {e}") from e


@app.put("/api/strategies/source")
def put_strategy_source(body: SourceIn) -> dict[str, Any]:
    """Replace a strategy file's text (rename = a new `name:`). Refused with 400 and the reasons unless it parses, loads
    and every rule evaluates on synthetic bars, and its name is not taken; the old text is backed up first."""
    from lemma.strategies import editor

    try:
        return editor.save(_spec_path(body.spec), body.text)
    except editor.EditError as e:
        raise HTTPException(400, {"message": "The strategy was not saved.", "errors": e.problems}) from e


@app.delete("/api/strategies")
def delete_strategy(spec: str = Query(..., min_length=1, max_length=300)) -> dict[str, Any]:
    """Move a strategy file to data/cache/strategy-trash/ (nothing is erased); it leaves the Tester, Screener and grades."""
    from lemma.strategies import editor

    return editor.delete(_spec_path(spec))


@app.get("/api/strategies/archive")
def strategy_archive() -> dict[str, Any]:
    """Deleted strategies still in data/cache/strategy-trash/, newest first, with why a restore would be refused now."""
    from lemma.strategies import editor

    return {"archive": editor.archive()}


class RestoreIn(BaseModel):
    file: str = Field(min_length=1, max_length=200)


@app.post("/api/strategies/restore")
def restore_strategy(body: RestoreIn) -> dict[str, Any]:
    """Put an archived strategy back at its old path, with its target rules; 400 with the reasons when it cannot."""
    from lemma.strategies import editor

    try:
        return editor.restore(body.file)
    except editor.EditError as e:
        raise HTTPException(400, {"message": "The strategy was not restored.", "errors": e.problems}) from e


@app.get("/api/strategies/grades")
def strategy_grades_route() -> JSONResponse:
    """A to F per strategy from its saved real-data backtests (synthetic left out), best first."""
    return JSONResponse(memo.kept("grades", _strategy_files(), lambda: sanitize({"grades": grade.strategy_grades()})))


# Improve jobs: the free grid search of backtest/improve.py (no AI) in a background thread. In memory only, so a
# server restart forgets them; the vault report and the saved result stay on disk.
IMPROVE_JOBS: dict[str, dict[str, Any]] = {}
MAX_IMPROVE_JOBS = 50
_improve_lock = threading.Lock()


class ImproveIn(BaseModel):
    spec: str
    symbol: str | None = None
    tf: str | None = None
    start: str | None = None


def _improve_view(out: dict[str, Any]) -> dict[str, Any]:
    """The part of improve()'s return the UI needs: winner with out-of-sample numbers, top 5 rows, report, result id."""
    def row(r: dict[str, Any]) -> dict[str, Any]:
        return {"combo": r["combo"], "is_expectancy_r": r["score"], "plateau_r": r["plateau"], "is_trades": r["trades"]}

    best, run = out.get("best"), out.get("run")
    if best and run:
        gates, wf, mc = run["gates"], out.get("walk_forward") or [], out.get("monte_carlo") or {}
        best = row(best) | {
            "oos": {k: run["stats"]["oos"].get(k) for k in ("trades", "win_rate_pct", "expectancy_r", "profit_factor",
                                                             "max_drawdown_pct")},
            "verdict": run["verdict"], "gates_passed": sum(g["pass"] for g in gates.values()), "gates_total": len(gates),
            "walk_forward": {"folds": len(wf), "positive": sum(1 for f in wf if (f["expectancy_r"] or 0) > 0)},
            "monte_carlo": {k: mc.get(k) for k in ("dd95_pct", "dd95_max_pct", "pass")}}
    elif best:
        best = row(best)
    report = out.get("report")
    with suppress(ValueError):
        report = report and Path(report).relative_to(ROOT)
    return {"best": best, "ranked_top": [row(r) for r in out["ranked"][:5]],
            "report": report and str(report), "result_id": ((run or {}).get("full") or {}).get("id")}


def _run_improve(job_id: str, path: Path, symbol: str | None, tf: str | None, start: str | None) -> None:
    try:
        patch = {"status": "done", **sanitize(_improve_view(improver.improve(path, symbol=symbol, tf=tf, start=start)))}
    except Exception as e:  # noqa: BLE001 (a provider, the engine or the YAML can fail; the job reports it)
        patch = {"status": "error", "error": f"{type(e).__name__}: {e}"[:300]}
    with _improve_lock:
        IMPROVE_JOBS[job_id].update(patch, finished=int(time.time()))


@app.post("/api/strategies/improve")
def improve_start(body: ImproveIn) -> dict[str, str]:
    path = _spec_path(body.spec)
    rel = path.relative_to(ROOT).as_posix()
    if body.symbol:
        _source(body.symbol)
    if body.tf and not TF_RE.fullmatch(body.tf):
        raise HTTPException(422, "tf must look like 15m, 1h, 4h, 1d or 1w.")
    if body.start and not DATE_RE.fullmatch(body.start):
        raise HTTPException(422, "start must be a date like 2024-01-31.")
    try:
        spec = load_spec(path)
        if not (body.symbol or spec.symbols):
            raise ValueError("it lists no symbols")
    except Exception as e:  # any parse problem is the strategy file's fault
        raise HTTPException(400, f"Could not read strategy {rel}: {e}. "
                                 "Fix the YAML (see docs/strategy-dsl.md) and try again.") from e
    if not spec_params(spec.raw):
        raise HTTPException(422, f"{rel} has no params: block, so there is nothing to tune. "
                                 "Add parameters with a grid (see docs/strategy-dsl.md).")
    symbol = body.symbol or spec.symbols[0]
    if why := engine.perp_problem(symbol):
        raise HTTPException(422, why)
    job_id = uuid.uuid4().hex[:12]
    with _improve_lock:
        if any(j["spec"] == rel and j["status"] == "running" for j in IMPROVE_JOBS.values()):
            raise HTTPException(409, f"An improve job for {rel} is already running. Wait for it to finish.")
        while len(IMPROVE_JOBS) >= MAX_IMPROVE_JOBS:  # forget the oldest finished job
            old = min((k for k, j in IMPROVE_JOBS.items() if j["status"] != "running"),
                      key=lambda k: IMPROVE_JOBS[k]["started"], default=None)
            if old is None:
                raise HTTPException(409, "Too many improve jobs are running. Wait for one to finish.")
            del IMPROVE_JOBS[old]
        IMPROVE_JOBS[job_id] = {"job_id": job_id, "status": "running", "spec": rel, "symbol": symbol,
                                "tf": body.tf or spec.timeframe, "started": int(time.time()), "finished": None,
                                "error": None, "best": None, "ranked_top": [], "report": None, "result_id": None}
    threading.Thread(target=_run_improve, args=(job_id, path, body.symbol, body.tf, body.start), daemon=True).start()
    return {"job_id": job_id}


@app.get("/api/strategies/improve/{job_id}")
def improve_status(job_id: str) -> dict[str, Any]:
    with _improve_lock:
        job = IMPROVE_JOBS.get(job_id)
        if job is None:
            raise HTTPException(404, f"No improve job with id '{job_id[:40]}'.")
        return dict(job)


@app.get("/api/backtests/{bt_id}")
def get_backtest(bt_id: str) -> JSONResponse:
    result = service.read_result(bt_id)
    if result is None:
        raise HTTPException(404, f"No saved backtest with id '{bt_id[:80]}'.")
    # the strategy's own targets, measured now so an edit in the tester shows at once (strategies/targets.py)
    result["targets"] = targets.evaluate(result.get("spec") or "", targets.measure_single(result))
    return JSONResponse(sanitize(result))


@app.get("/api/backtests/{bt_id}/monte-carlo")
def backtest_monte_carlo(bt_id: str, scope: str = Query("oos", pattern="^(oos|all)$"),
                         runs: int = Query(montecarlo.RUNS, ge=200, le=10_000),
                         model: str = Query("bootstrap", pattern="^(bootstrap|scenario|block)$"),
                         min_score: float = Query(0, ge=0, le=100),
                         seed: int = Query(montecarlo.SEED, ge=0, le=2**31 - 1)) -> JSONResponse:
    """Bootstrap of a saved result's trades (out-of-sample by default, the set the gate judges); see the batch route
    for `model`, `min_score` and `seed`."""
    result = service.read_result(bt_id)
    if result is None:
        raise HTTPException(404, f"No saved backtest with id '{bt_id[:80]}'.")
    cut = result.get("cut")
    trades = sorted(result.get("trades") or [], key=lambda t: t.get("entry_time") or 0)
    if scope == "oos":
        trades = [t for t in trades if cut is not None and (t.get("entry_time") or 0) >= cut]
    items = [(float(t["r"]), t.get("score")) for t in trades if isinstance(t.get("r"), int | float)]
    st = result.get("stats") or {}
    cost_r = _cost_r(_all_expectancy(st), (st.get("x2") or {}).get("expectancy_r"))
    out = _monte_carlo(items, result["spec"], runs, model, min_score, seed, cost_r)
    out.update(scope=scope, synthetic=result.get("synthetic", False))
    return JSONResponse(sanitize(out))


def _all_expectancy(st: dict[str, Any]) -> float | None:
    """Expectancy over every trade of the run, in-sample and out-of-sample: the set the 2x-cost run also covers.
    A single backtest saves it (`all`); a batch saves the two halves, so they are weighted by their trade counts."""
    e = (st.get("all") or {}).get("expectancy_r")
    if isinstance(e, int | float):
        return float(e)
    parts = [(h.get("trades") or 0, h.get("expectancy_r")) for h in (st.get("is") or {}, st.get("oos") or {})]
    parts = [(n, x) for n, x in parts if n and isinstance(x, int | float)]
    n = sum(k for k, _ in parts)
    return sum(k * x for k, x in parts) / n if n else None


def _cost_r(expectancy: Any, x2_expectancy: Any) -> float:
    """Average cost of one trade in R: the drop in expectancy from 1x to 2x costs over the same trades (the 2x run
    covers the whole period, so `expectancy` must too: see _all_expectancy). 0 = unknown, not applied."""
    if isinstance(expectancy, int | float) and isinstance(x2_expectancy, int | float):
        return max(0.0, float(expectancy) - float(x2_expectancy))
    return 0.0


def _monte_carlo(items: list[tuple[float, float | None]], spec: str, runs: int, model: str = "bootstrap",
                 min_score: float = 0, seed: int = montecarlo.SEED, cost_r: float = 0.0,
                 note: str = "") -> dict[str, Any]:
    """montecarlo.visual (or .scenario) over (R, confluence score) pairs at the spec's risk per trade, with the account
    and gate levels drawn in. min_score > 0 keeps only trades whose score reached it; trades without a score (older
    runs) cannot be filtered, so they are all kept and `filter_available` says so."""
    risk_pct, risk_from = 1.0, None  # None: the spec could not be read, so the default 1% is used
    with suppress(Exception):  # a moved or broken spec must not hide a saved result
        risk_pct = float(load_spec(ROOT / spec).risk.get("risk_per_trade_pct", 1.0))
        risk_from = spec
    limits = _yaml("risk")
    gates, account = limits.get("backtest_gates", {}), limits.get("account", {})
    limit = float(gates.get("monte_carlo_dd95_max_pct", 35))
    levels = [(label, float(v)) for label, v in (("Drawdown halt", account.get("drawdown_halt_pct")),
                                                 ("Backtest gate", gates.get("max_drawdown_pct")),
                                                 ("Monte Carlo limit", limit)) if v is not None]
    available = any(sc is not None for _, sc in items)
    if available and min_score > 0:
        kept = [r for r, sc in items if sc is not None and sc >= min_score]
    else:
        kept = [r for r, _ in items]
        if not available:
            note += "This run did not save each trade's confluence count: run the batch again to use this filter."
    if model == "scenario":
        out = montecarlo.scenario(kept, risk_pct, limit, cost_r=cost_r, runs=runs, seed=seed, levels=levels)
    else:
        out = montecarlo.visual(kept, risk_pct, limit, runs=runs, seed=seed, levels=levels, block=model == "block")
    out |= {"risk_from": risk_from, "model": model, "seed": seed, "min_score": min_score, "trades_total": len(items),
            "trades_kept": len(kept), "filter_available": available, "filter_note": note.strip() or None}
    return out


# ── routes: trade planner ────────────────────────────────────
class PlanIn(BaseModel):
    symbol: str = Field(min_length=1, max_length=64)
    side: str
    entry: float
    stop: float
    targets: list[float] = []
    equity: float


@app.post("/api/plan")
def plan(body: PlanIn) -> JSONResponse:
    try:
        out = risk.plan(body.symbol, body.side, body.entry, body.stop, body.targets, body.equity)
        if out["market"] == "idx":  # here and not in risk.plan: the bots round their own prices
            bands = _yaml("markets")["idx"]["tick_size_bands"]
            prices = [body.entry, body.stop, *body.targets]
            off = next((p for p in prices if p % snapshot.idx_tick(p, bands)), None)
            shown = body.entry if off is None else off
            out["checks"].append({"id": "price_step", "label": "Every price is one the exchange accepts", "pass": off is None,
                                  "value": shown, "limit": snapshot.idx_tick(shown, bands)})
            out["ok"] = out["ok"] and off is None
    except ValueError as e:
        raise HTTPException(422, str(e)) from e
    return JSONResponse(sanitize(out))


class SpokenPlanIn(BaseModel):
    text: str = Field(min_length=2, max_length=3000)
    symbol: str = Field(min_length=1, max_length=64)
    draft: dict[str, Any] = {}


@app.post("/api/plan/spoken")
def plan_spoken(body: SpokenPlanIn) -> JSONResponse:
    """A trade in his own words to the planner's fields (portfolio/spoken.py). One small Haiku call on his Claude plan."""
    try:
        return JSONResponse(spoken.fill(body.text.strip(), body.symbol, body.draft, lambda s: _quote(s)["last"]))
    except ValueError as e:
        raise HTTPException(422, str(e)) from e
    except (RuntimeError, subprocess.TimeoutExpired) as e:
        raise HTTPException(502, f"Could not fill the plan: {str(e)[:200]}") from e


# ── routes: paper broker (forwardtest/broker.py; paper only, nothing reaches an exchange) ──
class PaperOrderIn(BaseModel):
    symbol: str = Field(min_length=1, max_length=64)
    side: Literal["long", "short"]
    type: Literal["market", "limit", "stop"]
    price: float | None = None
    stop: float
    target: float
    leverage: float | None = Field(None, ge=1, le=200)  # crypto, forex, commodities; None = the highest past the stop
    at: float | None = Field(None, gt=0)  # market orders: the price on screen, filled at once; None = the last price


class PaperSetupKey(BaseModel):
    symbol: str = Field(min_length=1, max_length=64)
    spec: str = Field(min_length=1, max_length=300)
    side: Literal["long", "short"]
    order: Literal["market", "limit"] = "market"  # limit: the setup's limit plan (screener/limits.py)


class PaperSetupsIn(BaseModel):
    items: list[PaperSetupKey] = Field(min_length=1, max_length=60)
    job_id: str | None = Field(None, pattern="^[0-9a-f]{12}$")  # the scan on screen


class PaperAtIn(BaseModel):
    at: float | None = Field(None, gt=0)  # the price on screen; None = the last price


class PaperAmendIn(BaseModel):
    stop: float | None = None
    target: float | None = None


def _paper(fn: Callable[[], Any]) -> Any:
    try:
        return fn()
    except KeyError as e:
        raise HTTPException(404, str(e.args[0])) from e
    except (ValueError, DataError) as e:
        raise HTTPException(422, str(e)) from e


@app.get("/api/paper")
def paper_account() -> JSONResponse:
    """Sync fills against the bars since the last read, then the accounts, positions, orders and recent trades. The bots'
    ledger, with the trades made by hand before D-205."""
    return JSONResponse(sanitize(paper_broker.snapshot()))


@app.get("/api/paper/summary")
def paper_summary() -> JSONResponse:
    """The bots' ledger in totals, read from disk without prices or a sync."""
    return JSONResponse(sanitize(paper_broker.summary()))


@app.get("/api/paper/hand")
def paper_hand_account() -> JSONResponse:
    """The same for Rassam's own paper trades (forwardtest/hand.py)."""
    return JSONResponse(sanitize(paper_broker.snapshot(path=paper_hand.STORE)))


@app.post("/api/paper/orders")
def paper_place(body: PaperOrderIn) -> JSONResponse:
    """A market order fills at once ({ok, position, checks}); a limit or stop order waits ({ok, order, checks})."""
    _source(body.symbol)
    if body.type == "market":
        return JSONResponse(sanitize(_paper(lambda: paper_hand.open_now(body.symbol, body.side, body.stop, body.target, paper_hand.STORE,
                                                                        body.at, body.leverage))))
    return JSONResponse(sanitize(_paper(lambda: paper_broker.place(body.symbol, body.side, body.type, body.stop, body.target,
                                                                   body.price, leverage=body.leverage, path=paper_hand.STORE))))


@app.post("/api/paper/setups")
def paper_place_setups(body: PaperSetupsIn) -> JSONResponse:
    """The Screener popup's Paper buttons: a position at the last price for each setup, or a limit order at its limit plan,
    with the plan's stop and target and the setup saved on the trade. The levels come from the scan on disk, never from
    the request."""
    for it in body.items:
        _source(it.symbol)
    keys = [it.model_dump() for it in body.items]
    found = paper_setups.rows_for(keys, body.job_id, time.time())
    placed: dict[str, Any] = {}  # by order type: its results, in the order they were asked for
    for order, fn in (("market", paper_hand.open_setups), ("limit", paper_broker.place_setups)):
        rows = [f for k, f in zip(keys, found, strict=True) if f and k["order"] == order]
        placed[order] = iter(_paper(partial(fn, rows, path=paper_hand.STORE)) if rows else [])
    gone = {"ok": False, "refused": [], "error": "It is no longer in the last two days' scans. Run the scan again."}
    return JSONResponse(sanitize({"results": [
        next(placed[k["order"]]) if f else {**k, **gone} for k, f in zip(keys, found, strict=True)]}))


@app.delete("/api/paper/orders/{order_id}")
def paper_cancel(order_id: str) -> dict[str, bool]:
    _paper(lambda: paper_broker.cancel(order_id, path=paper_hand.ledger_of(order_id)))
    return {"ok": True}


@app.post("/api/paper/positions/{position_id}/close")
def paper_close(position_id: str, body: PaperAtIn) -> dict[str, bool]:
    """Rassam's own position closes at once; a bot's at the next bar's open."""
    if paper_hand.ledger_of(position_id) == paper_hand.STORE:
        _paper(lambda: paper_hand.close(position_id, paper_hand.STORE, body.at))
    else:
        _paper(lambda: paper_broker.close(position_id))
    return {"ok": True}


@app.post("/api/paper/positions/{position_id}/reverse")
def paper_reverse(position_id: str, body: PaperAtIn) -> JSONResponse:
    """Close the position and open the opposite one: at once for Rassam's own, at the next bar's open for a bot's.
    Answers like POST /api/paper/orders."""
    if paper_hand.ledger_of(position_id) == paper_hand.STORE:
        return JSONResponse(sanitize(_paper(lambda: paper_hand.reverse(position_id, paper_hand.STORE, body.at))))
    return JSONResponse(sanitize(_paper(lambda: paper_broker.reverse(position_id))))


@app.patch("/api/paper/positions/{position_id}")
def paper_amend(position_id: str, body: PaperAmendIn) -> dict[str, bool]:
    _paper(lambda: paper_broker.amend(position_id, body.stop, body.target, path=paper_hand.ledger_of(position_id)))
    return {"ok": True}


# ── routes: the forward-test brief (forwardtest/brief.py; rules on the paper ledger, no AI) ──
@app.get("/api/forward/briefs")
def forward_briefs() -> JSONResponse:
    """Finished daily and weekly briefs, newest first, and the key of the running day and week."""
    now = time.time()
    return JSONResponse(sanitize({"briefs": forward_brief.saved(),
                                  "current": {p: forward_brief.key_for(p, now) for p in forward_brief.PERIODS}}))


@app.get("/api/forward/brief")
def forward_brief_route(period: Literal["day", "week"] = "day", key: str | None = Query(None, max_length=10),
                        refresh: bool = False) -> JSONResponse:
    """One brief: the saved one for a finished day or week, worked out now for the running one (about 10 s for 30 trades)."""
    out = _paper(lambda: forward_brief.get(period, key, refresh))
    if out is None:
        raise HTTPException(404, "No paper trade was open or closed in that period.")
    return JSONResponse(out)


# ── routes: the crypto brief (brief/crypto.py; rules on free data, no AI) ──
@app.get("/api/crypto-brief")
def crypto_brief_route(key: str | None = Query(None, max_length=15)) -> JSONResponse:
    """The newest crypto brief, or the one named by `key`, and the list of saved ones."""
    brief = crypto_brief.load(key) if key else crypto_brief.latest()
    if key and brief is None:
        raise HTTPException(404, "There is no crypto brief with that key.")
    return JSONResponse(sanitize({"brief": brief, "keys": crypto_brief.keys()}))


@app.post("/api/crypto-brief")
def crypto_brief_build() -> JSONResponse:
    """Make the hourly brief again, up to the last 1h close, with its forecast (a few seconds, up to a minute)."""
    try:
        brief = crypto_brief.build(live=True)
    except Exception as e:  # network and provider errors: say it, keep the saved briefs
        raise HTTPException(502, f"The crypto brief could not be made: {str(e)[:200] or type(e).__name__}") from e
    return JSONResponse(sanitize({"brief": brief, "keys": crypto_brief.keys()}))


# ── routes: Insider, live on-chain feeds (data/onchain/, free public sources, no AI) ──
@app.get("/api/onchain")
def onchain_route(watch: bool = True) -> JSONResponse:
    """The Insider screen: large Bitcoin, Ethereum and stablecoin moves with exchange labels, Hyperliquid's top traders,
    Binance positioning, stablecoin supply and the neural core. Reading with watch (the default) starts the live
    feeds, which stop config/onchain.yaml watch_minutes after the last read; watch=false only reads (the hub)."""
    f = onchain_feed.feed()
    if watch:
        f.touch()
    return JSONResponse(sanitize(f.state()))


# ── routes: the forward-testing bot (forwardtest/bot.py; paper only, one small Claude call a check while it plays) ──
class ForwardBotIn(BaseModel):
    running: bool | None = None
    every_min: Literal[30, 60] | None = None
    kinds: list[Literal["intraday", "swing"]] | None = Field(None, min_length=1, max_length=2)
    early: bool | None = None  # early exits (forwardtest/early.py)
    early_rules: dict[str, bool] | None = None  # {rule: on}, rules the market's bot runs


@app.get("/api/forward-bot")
def forward_bot_route(market: Literal["crypto", "idx"] = "crypto") -> JSONResponse:
    """Play or pause, the current step, the market bot's open paper trades and its latest checks."""
    return JSONResponse(sanitize(forward_bot.status(market)))


@app.put("/api/forward-bot")
def forward_bot_settings(body: ForwardBotIn, market: Literal["crypto", "idx"] = "crypto") -> JSONResponse:
    """Play, pause or change a market's bot. Play starts the AI calls; Pause stops new orders, even in the middle of a check."""
    _paper(lambda: forward_bot.save_settings(body.running, body.every_min, body.kinds, market=market, early=body.early,
                                             early_rules=body.early_rules))
    return JSONResponse(sanitize(forward_bot.status(market)))


@app.get("/api/paper-books")
def paper_books_route() -> JSONResponse:
    """The paper strategies that are code, not YAML (round 19 on): letter, tested figures, live account, its green days, weeks and
    months beside the planned share (forwardtest/green_days.py), and where it stands against its pass and drop rules (paper_rules.py)."""
    from lemma.forwardtest import green_days, paper_rules

    split = ("on_exchanges", "in_bills", "bill_rate_pct", "top_up", "interest")  # Coin Desk only
    live = {s["rule"]: s for s in paper_books.statuses()}
    return JSONResponse(sanitize({"books": [
        {**b, "green": green_days.view(b["rule"], s["days"]), "plan": paper_rules.view(s), "split": {k: s[k] for k in split} if "in_bills" in s else None}
        for b in paper_books.listing() for s in [live[b["rule"]]]]}))


# ── routes: bots ─────────────────────────────────────────────
class BotRun(BaseModel):
    task: str = Field(min_length=1, max_length=8000)


def _steps(raw: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Steps for the Desk's flow panel: what runs (one name, or several at once), and when or why."""
    text = lambda v: str(v) if v else None
    out = []
    for s in raw:
        par = s.get("parallel")
        out.append({"id": str(s.get("id") or s.get("step") or ""),
                    "run": [str(x) for x in par] if par else ([str(s["run"])] if s.get("run") else []),
                    "parallel": bool(par), "gate": text(s.get("gate")), "when": text(s.get("when")),
                    "on_fail": text(s.get("on_fail")), "note": text(s.get("note"))})
    return out


@app.get("/api/bots")
def bots() -> dict[str, Any]:
    return {"bots": [{"id": b.id, "name": b.name, "role": b.role, "model": claude_cli.model_label(b.model), "steps": _steps(b.workflow),
                      "subagents": [{"name": n, "description": s.description}
                                    for n, s in [*b.subagents.items(), *b.borrowed.items()]]}
                     for b in Registry.load().bots.values() if b.enabled]}


@app.get("/api/workflows")
def workflows() -> dict[str, Any]:
    return {"workflows": [{"id": w.id, "name": w.name, "description": w.description, "trigger": w.trigger,
                           "steps": _steps(w.steps)} for w in Registry.load().workflows.values()]}


@app.post("/api/bots/{bot_id}/run")
def run_bot(bot_id: str, body: BotRun) -> dict[str, Any]:
    bot = Registry.load().bots.get(bot_id)
    if bot is None or not bot.enabled:
        raise HTTPException(404, f"Unknown bot '{bot_id[:40]}'. See GET /api/bots for the list.")
    started = time.perf_counter()
    try:
        out = claude_cli.run_bot(bot_id, body.task.strip(), report=True)  # answer + chart data for the report window
    except subprocess.TimeoutExpired as e:
        raise HTTPException(504, "The bot run timed out. Try a narrower task.") from e
    if not out.get("ok"):
        why = str(out.get("error") or out.get("result") or "the Claude CLI exited with an error")
        raise HTTPException(502, f"The bot run failed: {why[:300]}")
    return {"ok": True, "result": str(out.get("result", "")),
            "duration_s": round(time.perf_counter() - started, 1)}


@app.post("/api/bots/{bot_id}/start")
def start_bot_run(bot_id: str, body: BotRun) -> dict[str, str]:
    """Like /run, but answers at once with the key of the run, for GET /api/bots/live/<key>. The run belongs to the server:
    leaving or reloading the page does not end it, the stop route does."""
    bot = Registry.load().bots.get(bot_id)
    if bot is None or not bot.enabled:
        raise HTTPException(404, f"Unknown bot '{bot_id[:40]}'. See GET /api/bots for the list.")
    return {"key": claude_cli.start_live(bot_id, body.task.strip())}


@app.get("/api/bots/live")
def live_bot_runs() -> dict[str, Any]:
    """The bot runs going on now, so a page that was reloaded picks them up again. `improving`: the Improve jobs, which a
    restart would lose too. `make api-reload` waits for both: it counts the "key"s of this answer."""
    names = {b.id: b.name for b in Registry.load().bots.values()}
    with _improve_lock:
        improving = [{"key": k, "spec": j["spec"]} for k, j in IMPROVE_JOBS.items() if j["status"] == "running"]
    return {"runs": [{**r, "bot_name": names.get(r["bot"], r["bot"])} for r in claude_cli.live_runs()], "improving": improving}


@app.get("/api/bots/live/{key}")
def bot_run_events(key: str, after: int = Query(0, ge=0)) -> JSONResponse:
    """What a live run did after its first `after` events: start, step, step_done, think, say, then result (or error); `doc`
    carries a company page the run read, with its marked lines. The Desk draws its live view from these."""
    got = claude_cli.live_events(key, after)
    if got is None:
        raise HTTPException(404, "That run is not live any more. Its answer is in the history.")
    return JSONResponse(sanitize(got))


@app.get("/api/bots/runs")
def bot_runs(limit: int = Query(300, ge=1, le=2000)) -> JSONResponse:
    """Every question sent to a bot, newest first, without the answers (core/run_log.py)."""
    names = {b.id: b.name for b in Registry.load().bots.values()}
    rows = run_log.listing(claude_cli.runs_dir(), claude_cli.RUNS, limit)
    return JSONResponse({"runs": [{**r, "bot_name": names.get(r["bot"], r["bot"])} for r in rows]})


@app.get("/api/bots/runs/{run}")
def bot_run(run: str) -> JSONResponse:
    """One saved question with its answer; `run` is the `id` from the list."""
    rec = run_log.read(claude_cli.runs_dir(), run, claude_cli.RUNS)
    if rec is None:
        raise HTTPException(404, "That question is not in the history. Its file in logs/runs/ may have been removed.")
    return JSONResponse(rec)


@app.post("/api/bots/runs/{run_id}/stop")
def stop_bot_run(run_id: str) -> dict[str, bool]:
    """The Desk's Stop button: ends a live run (its stream then closes with an error event, status 499)."""
    if not claude_cli.stop_run(run_id):
        raise HTTPException(404, "No live run with that id. It may have finished already.")
    return {"ok": True}


@app.get("/api/heatmap")
def heatmap_route(market: str = "us") -> JSONResponse:
    if market not in heatmap.MARKETS:
        raise HTTPException(422, f"Market must be one of {', '.join(heatmap.MARKETS)}.")
    try:
        return JSONResponse(sanitize(heatmap.get(market)))
    except heatmap.HeatmapError as e:
        raise HTTPException(502, f"The {market} heatmap could not be loaded: {e} "
                                 "Try again in a minute.") from e


@app.get("/api/movers")
def movers_route(limit: int = Query(20, ge=1, le=50)) -> JSONResponse:
    try:
        return JSONResponse(sanitize(movers.get(limit)))
    except movers.MoversError as e:
        raise HTTPException(502, str(e)) from e


@app.get("/api/news/breaking")
def news_breaking_route() -> JSONResponse:
    """The top bar's bell: recent, high-impact, verified stories from all four news groups (rules: `breaking:` in
    config/news.yaml); built from the feeds' own 60 s cache, no AI. Declared before /api/news/{group}, or "breaking" would be read as a group."""
    try:
        return JSONResponse(sanitize(news.breaking()))
    except RuntimeError as e:  # every source failed: say so instead of "no breaking news"
        raise HTTPException(502, str(e)[:300]) from e


@app.get("/api/news/search")
def news_search_route(symbol: str = Query(..., min_length=1, max_length=40), hours: int = Query(72, ge=1, le=8760),
                      limit: int = Query(30, ge=1, le=5000)) -> JSONResponse:
    """Headlines about one stock or coin (Google News plus the group feeds, up to 90 days, fetched week by week past 7),
    newest first, with importance labels, an `about` flag and a code-written `digest`; cached 5 minutes; no AI, no tokens. Declared before /api/news/{group}, or "search" would be read as a group."""
    sym = symbol.strip()
    try:
        rep = news.search_report(sym, hours, limit)
    except RuntimeError as e:  # every source failed: say so instead of "no news"
        raise HTTPException(502, str(e)[:300]) from e
    items = rep["items"]
    return JSONResponse(sanitize({"symbol": sym, "group": news.group_of(sym), "hours": hours, "items": items,
                                  "sources": rep["sources"], "digest": news.digest(items, max(1, round(hours / 24)))}))


class NewsSummaryIn(BaseModel):
    symbol: str = Field(..., min_length=1, max_length=40)
    hours: int = Field(2160, ge=1, le=8760)
    refresh: bool = False


@app.get("/api/voice")
def voice_status_route() -> JSONResponse:
    """Can this computer turn speech into text, and is the model here? While it downloads: bytes so far, of size."""
    return JSONResponse(voice.status())


@app.post("/api/voice/setup")
def voice_setup_route() -> JSONResponse:
    """Start the one model download (190 MB). Poll GET /api/voice for how far it is."""
    return JSONResponse(voice.setup())


@app.post("/api/voice")
async def voice_route(request: Request, live: bool = False, near: str = Query("", max_length=400)) -> JSONResponse:
    """A recording (raw 16-bit mono samples at 16 kHz, two minutes at most) to text, on this computer. Nothing is stored.
    `live=1` reads a piece while the person still talks (quicker, with the second each sentence ends); `near`: tickers on screen,
    split by commas, that help with the spelling. An empty recording only wakes the reader up."""
    pcm = bytearray()
    async for chunk in request.stream():
        pcm += chunk
        if len(pcm) > voice.MAX_BYTES:
            raise HTTPException(413, "That recording is longer than two minutes. Ask in shorter pieces.")
    if len(pcm) % 2:
        raise HTTPException(422, "That is not a recording: 16-bit samples expected.")
    try:
        return JSONResponse(await run_in_threadpool(voice.transcribe, bytes(pcm), re.findall(r"[A-Z0-9]{2,10}", near.upper())[:12], live))
    except (RuntimeError, subprocess.TimeoutExpired) as e:
        raise HTTPException(502, f"Could not turn that into text: {str(e)[:200]}") from e


@app.post("/api/news/summary")
def news_summary_route(body: NewsSummaryIn) -> JSONResponse:
    """A short read of all the headlines about one symbol in the range, written by Haiku from the titles (low usage:
    about 80 headlines in, 170 words out, cached 6 hours per symbol and range). POST, so the foreign-Origin check
    keeps other web pages from spending Claude usage."""
    try:
        return JSONResponse(sanitize(news.ai_summary(body.symbol.strip(), body.hours, body.refresh)))
    except (RuntimeError, subprocess.TimeoutExpired) as e:
        raise HTTPException(502, f"The AI summary failed: {str(e)[:200]}") from e


@app.get("/api/news/{group}")
def news_route(group: str, limit: int = Query(60, ge=1, le=200)) -> JSONResponse:
    """Free headlines for us | idx | crypto (config/news.yaml), cached 60 s per group; no AI, so no tokens."""
    if group not in news.GROUPS:
        raise HTTPException(404, f"Unknown news group '{group[:20]}'. Use us, idx, crypto or macro.")
    return JSONResponse(sanitize(news.feed(group, limit)))


@app.get("/api/screener")
def screener_route(group: str = "crypto", venue: str = "all") -> JSONResponse:
    """The Screener screen's table: crypto perpetuals (Binance and Bybit, or one), or IDX / US stocks. Free data only."""
    if group not in ("idx", "us", "crypto"):
        raise HTTPException(422, "Group must be idx, us or crypto.")
    venues = (screener_crypto.ALL, *screener_crypto.VENUES)
    if group == "crypto" and venue not in venues:
        raise HTTPException(422, f"Venue must be one of {', '.join(venues)}.")
    try:
        data = screener_crypto.table(venue) if group == "crypto" else screener_stocks.table(group)
    except ScreenerError as e:
        where = ("crypto" if venue == "all" else venue.title()) if group == "crypto" else group.upper()
        raise HTTPException(502, f"The {where} screener could not be loaded: {e} Try again in a minute.") from e
    filters = (_yaml("screener").get("quick_filters") or {}).get("crypto" if group == "crypto" else "stocks", [])
    return JSONResponse(sanitize({**data, "group": group, "quick_filters": filters}))


def _warned(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Jakarta setups or picks with `avoid`, the warning of data/weak_quarter.py as it stands now. It removes and reorders nothing."""
    return [r | {"avoid": do_not_hold.lookup(r["symbol"])} if r["symbol"].startswith("IDX:") else r for r in rows]


def _warned_job(job: dict[str, Any] | None) -> dict[str, Any] | None:
    return job | {"result": job["result"] | {"rows": _warned(job["result"]["rows"])}} if job and job.get("result") else job


class ScanIn(BaseModel):
    market: str = Field(pattern="^(idx|us|crypto)$")
    kind: str = Field(pattern="^(intraday|swing)$")
    venue: str = Field(default="all", pattern="^(all|binance|bybit)$")


@app.post("/api/screener/scan")
def screener_scan_start(body: ScanIn) -> JSONResponse:
    """The Screener popup's Run: scan a market with its live strategies in a separate process (no AI, free data).
    Returns the job id; a scan of the same market, kind and venue still running is reused."""
    try:
        return JSONResponse({"job_id": screener_scan.start(body.market, body.kind, body.venue)})
    except screener_scan.ScanError as e:
        raise HTTPException(400, str(e)) from e


@app.get("/api/screener/scan/{job_id}")
def screener_scan_get(job_id: str) -> JSONResponse:
    job = screener_scan.get(job_id)
    if job is None:
        raise HTTPException(404, "No such scan. Run it again.")
    return JSONResponse(_warned_job(job))


@app.get("/api/screener/movers")
def screener_movers(venue: str = Query("all", pattern="^(all|binance|bybit)$"), top: int = Query(30, ge=5, le=100)) -> JSONResponse:
    """The pump bot's live list: the crypto perpetuals moving fastest and hardest now, with a pump stage and a long or
    short bias from the event study (src/lemma/backtest/pumps.py crypto_movers). No AI; built on the cached table."""
    from lemma.backtest import pumps
    if not hasattr(pumps, "crypto_movers"):
        raise HTTPException(503, "The movers scan is not built yet.")
    try:
        return JSONResponse(sanitize(pumps.crypto_movers(venue, top=top)))
    except ScreenerError as e:
        raise HTTPException(502, f"The {'crypto' if venue == 'all' else venue.title()} table could not be loaded: {e} Try again in a minute.") from e


@app.get("/api/screener/scan")
def screener_scan_latest(market: str = Query(..., pattern="^(idx|us|crypto)$"),
                         kind: str = Query(..., pattern="^(intraday|swing)$"),
                         venue: str = Query("all", pattern="^(all|binance|bybit)$")) -> JSONResponse:
    """The newest scan of this market and kind (null when there is none), so the popup opens on the last result."""
    return JSONResponse(_warned_job(screener_scan.latest(market, kind, venue if market == "crypto" else None)))


@app.get("/api/screener/today")
def screener_today(market: str = Query(..., pattern="^(idx|us|crypto)$"),
                   kind: str = Query(..., pattern="^(intraday|swing)$"),
                   venue: str = Query("all", pattern="^(all|binance|bybit)$"),
                   days_ago: int = Query(0, ge=0, le=screener_today_log.KEEP_DAYS - 1)) -> JSONResponse:
    """Today's scans of this market and kind and every setup they matched (the popup's Today view; resets at
    midnight in the display timezone). `days_ago=1`: yesterday's (the Yesterday view)."""
    out = screener_today_log.summary(market, kind, venue if market == "crypto" else None, days_ago=days_ago)
    return JSONResponse(sanitize(out | {"rows": _warned(out["rows"])}))


# ── routes: Setup Watch (the notification bell's setups, screener/watch.py) ──
class WatchSettingsIn(BaseModel):
    enabled: bool | None = None
    scans: dict[str, bool] | None = None
    min_grade: str | None = Field(default=None, pattern="^[ABCD]$")
    fired_only: bool | None = None
    sides: list[str] | None = Field(default=None, max_length=2)
    max_per_scan: int | None = Field(default=None, ge=1, le=30)


class WatchReadIn(BaseModel):
    ids: list[str] | None = Field(default=None, max_length=400)  # none: mark every notification read


@app.get("/api/watch")
def watch_route(limit: int = Query(100, ge=1, le=300)) -> JSONResponse:
    """The bell: newest setup notifications, the unread count, the alert settings and each watched scan's last run."""
    items = setup_watch.feed()
    return JSONResponse(sanitize({"items": items[:limit], "unread": sum(1 for i in items if not i.get("read")),
                                  "settings": setup_watch.settings(), "status": setup_watch.status(),
                                  "scans": list(setup_watch.SCANS)}))


@app.put("/api/watch/settings")
def watch_settings_route(body: WatchSettingsIn) -> JSONResponse:
    """Change what is alerted. Only the fields sent change; unknown scan keys and sides are dropped."""
    cur = setup_watch.settings()
    sent = body.model_dump(exclude_none=True)
    if "scans" in sent:
        sent["scans"] = cur["scans"] | sent["scans"]
    return JSONResponse(setup_watch.save_settings(cur | sent))


@app.post("/api/watch/read")
def watch_read_route(body: WatchReadIn) -> dict[str, int]:
    return {"marked": setup_watch.mark_read(body.ids)}


@app.delete("/api/watch")
def watch_clear_route() -> dict[str, bool]:
    setup_watch.clear()
    return {"cleared": True}


@app.get("/api/symbols")
def symbols_route(q: str = Query(..., min_length=1, max_length=24),
                  limit: int = Query(12, ge=1, le=50)) -> dict[str, Any]:
    """Type-ahead symbol search over free lists (Binance and Bybit USDT spot pairs and perpetuals, LQ45, S&P 500);
    watchlist ties rank first."""
    watch = [w["symbol"] for w in _watchlist(_yaml("markets"))]
    return {"results": symbols.search(q, watch, limit)}


@app.get("/api/snapshot")
def snapshot_route(symbol: str) -> JSONResponse:
    """Home quote panel: day stats, IDX ARA/ARB, key levels and recent sessions, from daily bars only (free data)."""
    _source(symbol)

    def fetch() -> dict[str, Any]:
        start = None if symbol.upper().startswith("SYNTH:") else \
            (datetime.now(UTC) - timedelta(days=420)).strftime("%Y-%m-%d")  # 52 weeks + 20-day warm-up
        df = _load(symbol, "1d", start)
        if len(df) < 2:
            raise HTTPException(502, f"{symbol} has fewer than two daily bars, so there is no change to show.")
        return sanitize(snapshot.build(symbol, df, _yaml("markets")))

    return JSONResponse(_cached(("snapshot", symbol), QUOTES_TTL, fetch))


@app.get("/api/research/pack")
def research_pack_route(symbol: str, refresh: bool = False) -> JSONResponse:
    """Research report numbers (price maths, cost distribution, flow, scenarios, verdict) from free data, no AI.
    Serves the file the last bot run or refresh wrote (data/cache/packs/), so the report shows what the bot read."""
    if _source(symbol) == "synthetic":
        raise HTTPException(422, "The research pack needs a real market symbol.")
    if not refresh and (hit := research_pack.saved(symbol)):
        return JSONResponse(hit)
    try:
        research_pack.write(symbol)
    except Exception as e:  # Yahoo and the exchanges fail in many ways; say which
        raise HTTPException(502, f"No research pack for {symbol}: {e}") from e
    return JSONResponse(research_pack.saved(symbol))


_stock_hits: dict[str, tuple[float, dict]] = {}
_coin_hits: dict[str, tuple[float, dict]] = {}
_analysis_lock = threading.Lock()


def _analysis(hits: dict[str, tuple[float, dict]], key: str, refresh: bool, build: Callable[[], Any],
              read: Callable[[], dict | None]) -> dict:
    """One stock or coin analysis build at a time, kept 5 minutes. Three builds at once starved every other route
    (even /health) for about four minutes on 2026-12-05. A request that waited for the lock reads the cache again,
    so two clicks on one symbol build it once; `refresh` accepts a build that finished while it waited. After 80 s in the
    queue it gives up: the screen stops waiting at 90 s, and a build nobody reads would hold up the next symbol."""
    hit = hits.get(key)
    if not refresh and hit and time.time() - hit[0] < 300:
        return hit[1]
    asked = time.time()
    if not _analysis_lock.acquire(timeout=80):
        raise HTTPException(503, "Other analyses are still being built. Try again in a minute.")
    try:
        hit = hits.get(key)
        if hit and (hit[0] >= asked if refresh else time.time() - hit[0] < 300):
            return hit[1]
        build()
        out = read() or {}
        hits[key] = (time.time(), out)
        return out
    finally:
        _analysis_lock.release()


@app.get("/api/stock/analysis")
def stock_analysis_route(symbol: str, refresh: bool = False) -> JSONResponse:
    """Everything the Brief's "Stock analysis" tab shows for one IDX stock: verdict and key insights first, then the
    exchange's own session figures, performance, foreign flow, strategy setups, the research pack, company, ownership,
    financials and corporate actions. Free data, no AI. Kept 5 minutes in memory; `refresh=1` rebuilds."""
    from lemma.research import stock

    try:
        key = stock.ticker_of(symbol)
    except DataError as e:
        raise HTTPException(422, str(e)) from e
    try:
        out = _analysis(_stock_hits, key, refresh, lambda: stock.write(symbol), lambda: stock.saved(symbol))
        return JSONResponse(out | {"avoid": do_not_hold.lookup(f"IDX:{key}")})
    except HTTPException:
        raise
    except DataError as e:
        raise HTTPException(404, str(e)) from e
    except Exception as e:  # the exchange's pages and Yahoo fail in many ways; say which
        raise HTTPException(502, f"No stock analysis for {symbol}: {e}") from e


@app.get("/api/coin/analysis")
def coin_analysis_route(symbol: str, refresh: bool = False) -> JSONResponse:
    """Everything the Brief's "Coin analysis" page shows for one Binance or Bybit coin: verdict first, then performance,
    funding and premium, Bitcoin's trend, time-series tests, strategy setups (long and short), the concept library read
    on the last closed bar, and the research pack. Free public data, no AI. Kept 5 minutes in memory; `refresh=1` rebuilds."""
    from lemma.research import coin

    try:
        key = coin.key_of(symbol)
    except DataError as e:
        raise HTTPException(422, str(e)) from e
    try:
        return JSONResponse(_analysis(_coin_hits, key, refresh, lambda: coin.write(key), lambda: coin.saved(key)))
    except HTTPException:
        raise
    except DataError as e:
        raise HTTPException(404, str(e)) from e
    except Exception as e:  # the exchanges fail in many ways; say which
        raise HTTPException(502, f"No coin analysis for {symbol}: {e}") from e


@app.get("/api/avgdown")
def avgdown_route(symbol: str, avg: float, lots: float | None = None, shares: float | None = None,
                  cancel: float | None = None, stages: Annotated[list[str] | None, Query()] = None,
                  targets: Annotated[list[float] | None, Query()] = None, equity: float | None = None,
                  gate: float | None = None) -> JSONResponse:
    """Average-down maths for one losing long on the last closed daily bar (portfolio/average_down.py, the same
    figures as `python -m lemma avgdown`): P&L and the gain that undoes it, break-even, the loss at the cancel
    level, each stage of an add plan, the checks against config/risk.yaml and the move: cut, add, trim, wait or hold.
    `lots` are the market's lots (IDX: 100 shares); `shares` overrides. The position is the caller's: nothing is
    guessed, saved or ordered. Free data, no AI."""
    from lemma.portfolio import average_down as ad
    from lemma.portfolio import risk

    if _source(symbol) == "synthetic":
        raise HTTPException(422, "The average-down check needs a real market symbol.")
    if not (shares or lots):
        raise HTTPException(422, "Give the position size: lots (or shares).")
    try:
        lot = float((risk._config()[0].get(risk.market_of(symbol)) or {}).get("lot_size", 0) or 1)
        out = ad.build(symbol, avg, shares or lots * lot, cancel=cancel, stages=[ad.parse_stage(s) for s in stages or []],
                       targets=targets or [], equity=equity, index_gate=gate)
    except (ValueError, DataError) as e:  # a plain sentence about the input or the bars
        raise HTTPException(422, str(e)) from e
    except Exception as e:  # the bar sources fail in many ways; say which
        raise HTTPException(502, f"No average-down check for {symbol}: {e}") from e
    return JSONResponse(sanitize(out))


@app.get("/api/stock/list")
def stock_list_route() -> JSONResponse:
    """Every IDX stock code in the exchange files Lemma has cached, with its name: the Stock analysis picker."""
    from lemma.research import stock

    ctx = stock.context()
    last = ctx.p["raw_close"].iloc[-1]
    return JSONResponse(sanitize({"stocks": [{"ticker": t, "name": ctx.names.get(t, "")} for t in sorted(last.dropna().index)]}))


# ── routes: IDX end-of-day brief ─────────────────────────────
FILE_LIMIT = 4096


def _raise_file_limit() -> int:
    """launchd starts the API with macOS's soft limit of 256 open files; on 2026-12-10 the worker reached it after 22 hours
    (pipes and sockets grew all day, yfinance's cache opens a handle per thread under load) and refused every request,
    the forward bots' checks included. Returns the soft limit now in force.
    shortcut: more headroom, not a fix for the slow pipe and socket growth; find that cause if it comes back."""
    import resource

    soft, hard = resource.getrlimit(resource.RLIMIT_NOFILE)
    want = FILE_LIMIT if hard == resource.RLIM_INFINITY else min(FILE_LIMIT, hard)
    if soft != resource.RLIM_INFINITY and soft < want:
        try:
            resource.setrlimit(resource.RLIMIT_NOFILE, (want, hard))
        except (ValueError, OSError):  # a system cap below `want`: keep what there is
            return soft
        return want
    return soft


@contextlib.asynccontextmanager
async def _lifespan(_app: FastAPI):  # starts the thread that writes each day's brief after the close
    if sys.platform != "win32":  # Windows has no `resource` module and no such per-process limit (D-203)
        logging.getLogger("uvicorn.error").info("Open-file limit: %s", _raise_file_limit())
    # from 40: with a few feeds slow at once, the screens' own files and the quick routes must still find a free thread
    to_thread.current_default_thread_limiter().total_tokens = 120
    brief_daily.start()
    q_vol.start_watch()  # keeps a saved volatility surface for the hours Yahoo has no option quotes
    q_gex.start_watch()  # same for dealer gamma: Yahoo blanks open interest outside US hours
    forward_brief.start()  # writes each finished day's and week's forward-test brief
    setup_watch.start()  # reruns the Screener scan when bars close and fills the notification bell
    crypto_brief.start()  # makes the crypto brief a minute after every 1h close, and the daily record at 00:05 UTC
    forward_bot.start()  # the forward-testing bot's loop; it does nothing until Rassam presses Play
    yield
    claude_cli.stop_all()


app.router.lifespan_context = _lifespan  # this FastAPI has no startup hooks; the router's lifespan is the supported way


def _breadth_history(date: str, sessions: int = 120) -> list[dict[str, Any]]:
    """Share of all IDX stocks above their own 20- and 50-day average, in percent, for the sessions up to `date`."""
    from lemma.data import breadth

    t = breadth.table("idx")
    if t is None:
        return []
    t = t.loc[:date, ["above20", "above50"]].dropna().tail(sessions)
    return [{"date": str(d)[:10], "above20": round(a * 100, 1), "above50": round(c * 100, 1)}
            for d, a, c in zip(t.index, t["above20"], t["above50"], strict=True)]


@app.get("/api/brief")
def brief_route(date: str | None = None, refresh: bool = False) -> JSONResponse:
    """The IDX end-of-day brief (IHSG recap, next-session range, picks, risk map, chart drawings) as saved in
    data/briefs/. No AI. `refresh=1` fetches the newest bars and rewrites the newest brief (10 to 60 seconds)."""
    if date is not None and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date):
        raise HTTPException(422, "date must look like 2026-11-23.")
    if refresh:
        try:
            brief_daily.refresh(force=True)
        except Exception as e:  # Yahoo and the exchange fail in many ways; say which
            raise HTTPException(502, f"The brief could not be rebuilt: {e}") from e
    b = brief_build.saved(date)
    if b is None:
        raise HTTPException(404, f"No brief saved for {date}." if date else
                            "No brief saved yet. Build one with refresh=1 or `python -m lemma brief --update`.")
    if b.get("night_known") is None:  # the US session after this brief may have finished since it was written
        b["night_known"] = brief_daily.morning(b["date"])
    if b.get("breadth"):  # read from the breadth table, so briefs saved before this existed have it too
        b["breadth"]["history"] = _breadth_history(b["date"])
    b["dates"] = sorted((p.stem for p in brief_build.BRIEFS.glob("20*.json")), reverse=True)[:60]
    if b.get("picks") and b["date"] == b["dates"][0]:  # the warning is today's: an older brief's picks go without it
        b["picks"] = {kind: _warned(rows) for kind, rows in b["picks"].items()}
    return JSONResponse(b)


@app.get("/api/brief/call")
def brief_call() -> JSONResponse:
    """The IHSG direction call (next session, the one after, five sessions) from brief/predict.py: evening and morning
    probabilities, what drove them, and the out-of-sample record with its Monte Carlo interval. Recomputed from the
    newest finished bars, so the morning call appears once the US session has closed. No AI."""
    from lemma.brief import predict

    return _quant(("brief-call",), 900, predict.call_view)


@app.get("/api/horizons")
def horizons_route(group: str = Query("idx", pattern="^(idx|crypto|world)$")) -> JSONResponse:
    """Where each market of a Brief page may be in a day, a week, a month, three months, a year and three years
    (brief/horizons.py): 50% and 80% ranges, how often it rose before, and each span's test record. No AI."""
    from lemma.brief import horizons

    return _quant(("horizons", group), 900, lambda: horizons.markets(group))


@app.get("/api/commodity-picks")
def commodity_picks_route() -> JSONResponse:
    """The commodities on which the facts of round 22 agree: a dated list, made by hand with wire_commodity_picks.py of
    round 22, that ends 60 trading days after its date. No AI."""
    d = json.loads((ROOT / "config" / "round22" / "commodity_picks.json").read_text(encoding="utf-8"))
    return JSONResponse({**d, "expired": datetime.now(UTC).date().isoformat() > d["until"]})


@app.get("/api/brief/week")
def brief_week(date: str | None = None, refresh: bool = False, sofar: bool = False) -> JSONResponse:
    """This week in world markets (brief/week.py): every market's week with charts, cross-market signals with what
    followed them before, nine risk gauges, next week's call for 19 markets with each one's out-of-sample record and 80%
    range, positioning, sentiment, the calendar and the written thesis when one is saved. Built once a week from free
    data and saved; `refresh=1` rebuilds it (10 to 60 seconds). `sofar=1` is the running week instead: last Friday's
    close to each market's newest finished close, with the finished week's calls and their moves so far. No AI."""
    from lemma.brief import week

    if date is not None and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date):
        raise HTTPException(422, "date must look like 2026-12-04.")
    if refresh:
        try:
            built = sanitize(week.so_far(refresh=True) if sofar else week.latest(refresh=True))
        except Exception as e:  # Yahoo fails in many ways; say which
            raise HTTPException(502, f"The weekly report could not be rebuilt: {e}") from e
        with _cache_lock:  # or the week from before the rebuild comes back when World is opened again
            for k in [k for k in _cache if k[:2] == ("quant", "brief-week")]:
                del _cache[k]
        return JSONResponse(built)
    if sofar:
        return _quant(("brief-week", "sofar"), 900, week.so_far)
    return _quant(("brief-week", date), 300, lambda: week.latest(date))


_thesis_lock = threading.Lock()


@app.post("/api/brief/week/thesis")
def week_thesis(again: bool = False, retry: bool = False) -> JSONResponse:
    """The written thesis of the last finished week, and the World Desk run that writes it (key: GET /api/bots/live/<key>).
    The World week page asks each time it opens: a run going on is joined, a missing thesis starts one, and a run that failed or
    was stopped says why instead of starting over by itself. `retry=1` (Try again) starts one all the same when there is no
    thesis. `again=1` (Rebuild) also writes a new one over the desk's own, never over a note somebody else wrote. A run is ten
    agents on the Claude plan, about a quarter of an hour."""
    from lemma.brief import week

    ends = week.dates()
    if not ends:
        raise HTTPException(409, "The weekly report is not built yet, and the thesis is written from it.")
    end = ends[0]
    with _thesis_lock:  # two windows opened at once start one run
        now = week.thesis(pd.Timestamp(end))
        out: dict[str, Any] = {"week": end, "thesis": now, "key": None, "problem": None}
        mine = lambda task: f"week: {end}" in task or "week: latest" in task
        out["key"] = next((r["key"] for r in claude_cli.live_runs() if r["bot"] == "world" and mine(r["task"])), None)
        if out["key"] or (now and not (again and now["by_desk"])):
            return JSONResponse(out)
        if end != week.week_end().date().isoformat():  # a newer week is over and its report is still being built: never pay for the old one
            return JSONResponse({**out, "problem": None if now else "The newest week's report is not ready yet. The thesis is written from it."})
        if not (again or retry):
            tries = [r for r in run_log.listing(claude_cli.runs_dir(), claude_cli.RUNS) if r["bot"] == "world" and f"week: {end}" in r["question"]]
            # one more go by itself when the app was closed under the first, once that run cannot still be going in another window's backend
            over = len(tries) == 1 and tries[0]["status"] == "cut" and time.time() - tries[0]["started"] > run_log.LONGEST_S
            if tries and not over:
                why = (run_log.read(claude_cli.runs_dir(), tries[0]["id"], claude_cli.RUNS) or {}).get("error")
                return JSONResponse({**out, "problem": why or "The World Desk finished without saving the thesis."})
        out["key"] = claude_cli.start_live("world", week.thesis_task(end, again=bool(now)))
    return JSONResponse(out)


@app.get("/api/brief/simulation")
def brief_simulation(days: int = Query(21, ge=5, le=63)) -> JSONResponse:
    """Monte Carlo simulation of the IHSG for the next `days` sessions (filtered historical simulation, 5,000 paths):
    percentile bands, odds of an up close by horizon, odds of touching -5%, -10% and +5%, sample paths, and how the
    same simulation's 5-day bands held when rerun at 79 past dates since 2020."""
    from lemma.brief import predict

    def build() -> dict[str, Any]:
        close = predict.features(predict.download(), predict.official_close())["close"]
        return {**predict.simulate(close, days=days), "check": predict.simulate_check(close, days=5)}
    return _quant(("brief-sim", days), 900, build)


@app.get("/api/usage")
def usage_route() -> dict[str, Any]:
    return {"claude": usage.get()}


class AgentFileIn(BaseModel):
    path: str = Field(..., min_length=1, max_length=300)
    text: str
    base_hash: str = Field(..., min_length=1, max_length=64)


def _file_problem(e: agent_files.FileProblem) -> HTTPException:
    return HTTPException(e.status, {"message": str(e), "errors": e.errors} if e.errors else str(e))


@app.get("/api/agent-files")
def agent_file(path: str = Query(..., min_length=1, max_length=300)) -> dict[str, Any]:
    """A file behind the workflow map, for the Desk's editor: text plus a hash to save against."""
    try:
        return agent_files.read(path)
    except agent_files.FileProblem as e:
        raise _file_problem(e) from e


@app.put("/api/agent-files")
def agent_file_save(body: AgentFileIn) -> dict[str, Any]:
    """Save it if it parses, adds no registry error and nobody changed it meanwhile; then rebuild the map."""
    try:
        return agent_files.save(body.path, body.text, body.base_hash)
    except agent_files.FileProblem as e:
        raise _file_problem(e) from e


@app.get("/api/agent-map")
def agent_map() -> JSONResponse:
    # shortcut: the builder lives in scripts/agent_canvas.py (a script, not the package), so it is
    # loaded by path on each call; move it into lemma.core if a third caller appears.
    spec = importlib.util.spec_from_file_location("agent_canvas", ROOT / "scripts" / "agent_canvas.py")
    if spec is None or spec.loader is None:
        raise HTTPException(500, "The agent map builder (scripts/agent_canvas.py) is missing.")
    builder = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(builder)
    try:
        return JSONResponse(sanitize(builder.build_payload()))
    except (KeyError, ValueError, OSError) as e:  # a broken agent.yaml or workflow reference
        raise HTTPException(500, f"The agent map could not be built: {str(e)[:200]}. "
                                 "Run `make check` to see which agent or workflow file is wrong.") from e


# ── static UI (keep last: a "/" mount shadows any route registered after it) ──
# ── routes: quant ────────────────────────────────────────────
# Seconds each Quant source is kept: daily bars, weekly CFTC reports, daily Treasury curves, delayed option
# quotes, annual World Bank data, and a calendar whose publisher asks for at most one fetch an hour.
QUANT_TTL = {"prices": 900, "cot": 6 * 3600, "rates": 3600, "vol": 600, "vix": 900, "gex": 600, "liq": 300, "range": 900, "countries": 24 * 3600, "calendar": 3600}


def _quant(key: tuple[Any, ...], ttl: float, fn: Callable[[], Any]) -> JSONResponse:
    """A cached Quant payload. A source that fails or has no data is a 502 with the reason, never an empty chart."""
    try:
        return JSONResponse(_cached(("quant", *key), ttl, lambda: sanitize(fn())))
    except HTTPException:
        raise
    except (DataError, ValueError) as e:
        raise HTTPException(502, str(e)) from e
    except Exception as e:
        raise HTTPException(502, f"The data source did not answer ({type(e).__name__}). Try again in a minute.") from e


def _quant_asset(key: str) -> tuple[str, str, str]:
    k = key.upper()
    if k not in q_data.ASSETS:
        raise HTTPException(404, f"Unknown asset '{key[:20]}'. Known: {', '.join(q_data.ASSETS)}.")
    return (k, *q_data.ASSETS[k])


def _cot_frames(report: str) -> dict[str, pd.DataFrame]:
    codes = [code for _, _, code, second in q_cot.MARKETS if report == "legacy" or second == report]
    return _cached(("quant-raw", "cot", report), QUANT_TTL["cot"], lambda: q_cot.frames(report, codes))


@app.get("/api/quant/meta")
def quant_meta() -> dict[str, Any]:
    return {"assets": [{"key": k, "name": n, "group": q_data.GROUP_OF[k]} for k, (n, _) in q_data.ASSETS.items()],
            "groups": list(q_data.GROUPS),
            "cot": [{"key": k, "label": lb, "report": q_cot.REPORT_NAME[r]} for k, lb, _, r in q_cot.MARKETS],
            "vol": [{"key": k, "name": n} for k, (n, _) in q_vol.UNDERLYINGS.items()],
            "horizons": list(q_stats.HORIZONS)}


@app.get("/api/quant/distribution")
def quant_distribution(asset: str = "NQ") -> JSONResponse:
    """Histogram of the last 1,500 daily returns against a normal curve (Yahoo daily bars)."""
    k, name, yahoo = _quant_asset(asset)
    return _quant(("dist", k), QUANT_TTL["prices"],
                  lambda: {"key": k, "name": name, **q_stats.distribution(q_data.closes(yahoo))})


@app.get("/api/quant/diagnostics")
def quant_diagnostics(asset: str = "IHSG") -> JSONResponse:
    """ADF, Ljung-Box (returns and squared returns), Jarque-Bera and variance ratios on the last 1,500 daily closes,
    each with its trading reading (quant/diagnostics.py)."""
    k, name, yahoo = _quant_asset(asset)
    return _quant(("diag", k), QUANT_TTL["prices"],
                  lambda: {"key": k, "name": name, **q_diag.profile(q_data.closes(yahoo))})


COINT_DEFAULT = "IDX:BBCA,IDX:BBRI,IDX:BMRI,IDX:BBNI"


@app.get("/api/quant/coint")
def quant_coint(symbols: str = COINT_DEFAULT, years: int = 5) -> JSONResponse:
    """Johansen (and Engle-Granger for a pair) on 2-6 symbols' daily closes over the last `years` years."""
    syms = list(dict.fromkeys(s.strip().upper() for s in symbols.split(",") if s.strip()))
    if not 2 <= len(syms) <= 6:
        raise HTTPException(400, "Give 2 to 6 symbols, comma separated.")
    years = min(max(years, 2), 15)
    start = (pd.Timestamp.now(tz="UTC") - pd.DateOffset(years=years)).strftime("%Y-%m-%d")

    def build() -> dict[str, Any]:
        def one(s: str) -> pd.Series:
            c = load_ohlcv(s, "1d", start)["close"]
            c.index = pd.DatetimeIndex(c.index).tz_localize(None).normalize() if c.index.tz else c.index.normalize()
            return c[~c.index.duplicated(keep="last")]
        df = pd.concat({s: one(s) for s in syms}, axis=1).dropna()
        out = {"symbols": syms, "since": str(df.index[0].date()), "asof": str(df.index[-1].date()),
               **q_diag.johansen(df)}
        if len(syms) == 2:
            out["engle_granger"] = q_diag.engle_granger(np.log(df[syms[0]].to_numpy()), np.log(df[syms[1]].to_numpy()))
        return out
    return _quant(("coint", ",".join(syms), years), QUANT_TTL["prices"], build)


def _returns_row(item: tuple[str, tuple[str, str]]) -> dict[str, Any]:
    """One asset's change over the six horizons; a Yahoo failure keeps the row, with null returns."""
    k, (name, yahoo) = item
    try:
        close = q_data.closes(yahoo)
        return {"key": k, "name": name, "asof": close.index[-1].date().isoformat(),
                "returns": q_stats.horizon_returns(close)}
    except Exception as e:  # noqa: BLE001 - reported as a row without numbers
        logging.getLogger("uvicorn.error").warning("No prices for %s (%s): %s: %s", k, yahoo, type(e).__name__, str(e)[:160])
        return {"key": k, "name": name, "asof": None, "returns": None}


@app.get("/api/quant/returns")
def quant_returns() -> JSONResponse:
    """Every Quant asset's change over six horizons. An asset Yahoo fails on keeps its row, with null returns."""

    def build() -> dict[str, Any]:
        with ThreadPoolExecutor(max_workers=8) as pool:
            rows = list(pool.map(_returns_row, ((k, q_data.ASSETS[k]) for k in q_data.RETURNS)))
        if not any(r["returns"] for r in rows):
            raise DataError("Yahoo returned no daily bars for any asset.")
        return {"horizons": list(q_stats.HORIZONS), "rows": rows}

    return _quant(("returns",), QUANT_TTL["prices"], build)


@app.get("/api/quant/world-markets")
def quant_world_markets() -> JSONResponse:
    """Each economy's main stock index over six horizons, for the World map's Markets layer (keyed by ISO alpha-3)."""
    def build() -> dict[str, Any]:
        with ThreadPoolExecutor(max_workers=6) as pool:  # 38 Yahoo histories; more at once and Yahoo starts refusing
            rows = list(pool.map(_returns_row, ((q_data.MARKET_OF[c], q_data.ASSETS[q_data.MARKET_OF[c]]) for c in q_data.MARKET_OF)))
        if not any(r["returns"] for r in rows):
            raise DataError("Yahoo returned no daily bars for any stock index.")
        return {"horizons": list(q_stats.HORIZONS), "rows": [{**r, "country": c} for c, r in zip(q_data.MARKET_OF, rows, strict=True)]}

    return _quant(("world-markets",), QUANT_TTL["prices"], build)


@app.get("/api/quant/seasonality")
def quant_seasonality(asset: str = "ES", years: int = Query(15, ge=5, le=40)) -> JSONResponse:
    """Calendar patterns over the last `years` full years, with the current year beside them."""
    k, name, yahoo = _quant_asset(asset)
    return _quant(("season", k, years), QUANT_TTL["prices"],
                  lambda: {"key": k, "name": name, **q_stats.seasonality(q_data.closes(yahoo), years)})


@app.get("/api/quant/cot")
def quant_cot() -> JSONResponse:
    """Speculators' net position and COT index in every tracked futures market (CFTC, weekly)."""
    return _quant(("cot",), QUANT_TTL["cot"], lambda: q_cot.summary(_cot_frames("legacy")))


@app.get("/api/quant/cot/{key}")
def quant_cot_detail(key: str) -> JSONResponse:
    """One market: every trader group in the Legacy report and in its second report, plus 3 years of net positions."""
    if key.upper() not in {m[0] for m in q_cot.MARKETS}:
        raise HTTPException(404, f"Unknown COT market '{key[:20]}'. Known: {', '.join(m[0] for m in q_cot.MARKETS)}.")
    _, _, code, second = q_cot.market(key)

    def build() -> dict[str, Any]:
        legacy = _cot_frames("legacy").get(code)
        if legacy is None or len(legacy) < 2:
            raise DataError(f"The CFTC returned no Legacy rows for {key.upper()}.")
        return q_cot.detail(key, legacy, _cot_frames(second).get(code))

    return _quant(("cot", key.upper()), QUANT_TTL["cot"], build)


@app.get("/api/quant/rates")
def quant_rates() -> JSONResponse:
    """US Treasury yield curve by week for two years, headline yields, and the rates and volatility table."""
    return _quant(("rates",), QUANT_TTL["rates"], q_rates.build)


@app.get("/api/quant/vol")
def quant_vol(asset: str = "NDX") -> JSONResponse:
    """Implied volatility surface (moneyness x expiry) solved from Deribit (BTC, ETH; live 24/7) or Yahoo (NDX; US hours, saved copy otherwise) option quotes."""
    if asset.upper() not in q_vol.UNDERLYINGS:
        raise HTTPException(404, f"Unknown option underlying '{asset[:20]}'. Known: {', '.join(q_vol.UNDERLYINGS)}.")
    return _quant(("vol", asset.upper()), QUANT_TTL["vol"], lambda: q_vol.surface(asset))


@app.get("/api/quant/vix")
def quant_vix() -> JSONResponse:
    """VIX family now, two years of VIX / VIX3M / VVIX / realised vol, and the measured S&P 500 outcome by VIX handle."""
    return _quant(("vix",), QUANT_TTL["vix"], q_vix.build)


@app.get("/api/quant/gex")
def quant_gex(asset: str = "NDX") -> JSONResponse:
    """Dealer gamma exposure by strike (SPX, NDX, QQQ) from Yahoo chains; the saved US-hours copy when OI is blanked."""
    if asset.upper() not in q_gex.UNDERLYINGS:
        raise HTTPException(404, f"Unknown GEX underlying '{asset[:20]}'. Known: {', '.join(q_gex.UNDERLYINGS)}.")
    return _quant(("gex", asset.upper()), QUANT_TTL["gex"], lambda: q_gex.profile(asset))


IMPLIED_INDEX = {"ES": ("VIX", "^VIX"), "NQ": ("VXN", "^VXN")}  # the implied-volatility index set beside a GARCH forecast
MEANREV = ("VIX", "VIX3M", "VVIX", "VXN")


@app.get("/api/quant/heston")
def quant_heston(asset: str = "BTC") -> JSONResponse:
    """Heston stochastic-volatility model fitted to the option surface: parameters, fit error against a flat volatility
    per expiry, the option-implied (risk-neutral) density of the price by horizon, ranges and +-10% odds."""
    key = asset.upper()
    if key not in q_vol.UNDERLYINGS:
        raise HTTPException(404, f"Unknown option underlying '{asset[:20]}'. Known: {', '.join(q_vol.UNDERLYINGS)}.")
    # the surface comes through the same cache entry as /api/quant/vol, so the two tabs share one fetch of the quotes
    surface = lambda: _cached(("quant", "vol", key), QUANT_TTL["vol"], lambda: sanitize(q_vol.surface(key)))
    return _quant(("heston", key), QUANT_TTL["vol"], lambda: q_stoch.heston(surface()))


@app.get("/api/quant/models")
def quant_models(asset: str = "ES") -> JSONResponse:
    """GARCH(1,1) volatility forecast and Merton jump fit on an asset's daily closes, each with its measured check."""
    k, name, yahoo = _quant_asset(asset)
    imp = IMPLIED_INDEX.get(k)

    def build() -> dict[str, Any]:
        implied = q_data.closes(imp[1]) if imp else None
        return {"key": k, "name": name, "implied_name": imp[0] if imp else None,
                **q_stoch.asset_models(q_data.closes(yahoo), implied)}
    return _quant(("models", k), QUANT_TTL["prices"], build)


@app.get("/api/quant/pair")
def quant_pair(pair: str = "BBCA-BBRI") -> JSONResponse:
    """A two-leg spread fitted on 2018-2023 and carried forward, with the rolling Engle-Granger p (quant/arb.py)."""
    if pair not in q_arb.PAIRS:
        raise HTTPException(400, f"Pick one of {', '.join(q_arb.PAIRS)}.")
    y, x, label = q_arb.PAIRS[pair]
    return _quant(("pair", pair), QUANT_TTL["prices"], lambda: {
        "key": pair, "label": label, "legs": [y, x], **q_arb.pair(q_risk.closes_any(y), q_risk.closes_any(x))})


@app.get("/api/quant/credit")
def quant_credit() -> JSONResponse:
    """Moody's Baa spread (FRED BAA10Y) against the S&P 500, weekly, with leads and lags (quant/arb.py)."""
    return _quant(("credit",), QUANT_TTL["rates"], lambda: q_arb.credit(q_macro.fetch_fred("BAA10Y"), q_risk.closes_any("ES")))


@app.get("/api/quant/sentiment")
def quant_sentiment() -> JSONResponse:
    """Risk-appetite percentiles since 2007 (now, 1 and 3 months ago, 100 = most risk-on) and the realised-vol shock line
    for the S&P 500 and the IHSG (quant/sentiment.py). Describes today: measured to give no 1-3 month direction."""
    def build() -> dict[str, Any]:
        shock = {k: {"name": q_data.ASSETS[k][0], **q_sent.vol_shock(q_data.closes(q_data.ASSETS[k][1]))} for k in ("ES", "IHSG")}
        for v in shock.values():
            v["episodes"] = [d for d in v["episodes"] if d >= "2007-01-01"]  # the panel's own window
        return {**q_sent.percentiles(), "shock": shock}
    return _quant(("sentiment",), QUANT_TTL["rates"], build)


@app.get("/api/quant/risk")
def quant_risk(asset: str = "IHSG") -> JSONResponse:
    """VaR and expected shortfall (with a breach count), drawdown and time under water, weekly beta and its drift,
    three volatility estimators and the random walk's √n rule, for a Quant asset or an IDX stock (quant/risk.py)."""
    a = asset.strip().upper()
    if ":" in a:
        if not re.fullmatch(r"IDX:[A-Z0-9]{2,6}", a):
            raise HTTPException(400, "Give a Quant asset key or an IDX stock such as IDX:BBRI.")
        name, bench_key = a, "IHSG"
    else:
        k, name, _ = _quant_asset(a)
        a, bench_key = k, q_risk.BENCH.get(k, "ES")

    def build() -> dict[str, Any]:
        close = q_risk.closes_any(a)
        bench = q_data.closes(q_data.ASSETS[bench_key][1])
        return {"key": a, "name": name, "bench": {"key": bench_key, "name": q_data.ASSETS[bench_key][0]},
                **q_risk.profile(close, bench)}
    return _quant(("risk", a), QUANT_TTL["prices"], build)


@app.get("/api/quant/meanrev")
def quant_meanrev(index: str = "VIX") -> JSONResponse:
    """Mean reversion (Ornstein-Uhlenbeck on the log level) of a Cboe volatility index: half-life, long-run level,
    the path it implies for the next 63 sessions and its out-of-sample error against 'it stays where it is'."""
    key = index.upper()
    if key not in MEANREV:
        raise HTTPException(404, f"Unknown index '{index[:20]}'. Known: {', '.join(MEANREV)}.")
    return _quant(("meanrev", key), QUANT_TTL["vix"],
                  lambda: {"key": key, **q_stoch.mean_reversion(q_data.closes(q_vix.FAMILY[key]))})


@app.get("/api/quant/macro")
def quant_macro() -> JSONResponse:
    """Liquidity, credit, real yield, dollar and curve series from FRED, lagged to their publication dates."""
    return _quant(("macro",), QUANT_TTL["rates"], q_macro.board)


LIQ_SYMBOLS = ("BTCUSDT", "ETHUSDT", "SOLUSDT")


@app.get("/api/crypto/liquidations")
def crypto_liquidations(symbol: str = "BTCUSDT", days: int = 30) -> JSONResponse:
    """Estimated liquidation map (Bybit 5-minute OI x assumed leverage mix): USD per 0.1% bin within +-10% of price."""
    if symbol.upper() not in LIQ_SYMBOLS:
        raise HTTPException(404, f"Unknown symbol '{symbol[:20]}'. Known: {', '.join(LIQ_SYMBOLS)}.")
    days = max(7, min(days, 180))
    return _quant(("liq", symbol.upper(), days), QUANT_TTL["liq"], lambda: liq.snapshot(symbol.upper(), days))


@app.get("/api/quant/range")
def quant_range(asset: str = "NQ") -> JSONResponse:
    """Next session's high-low range forecast (HAR, with the implied-vol index where one exists): median, 80% band,
    residual quantiles for sizing, contract specs, and the out-of-sample record against the naive forecast."""
    if asset.upper() not in q_range.ASSETS:
        raise HTTPException(404, f"Unknown asset '{asset[:20]}'. Known: {', '.join(q_range.ASSETS)}.")
    return _quant(("range", asset.upper()), QUANT_TTL["range"], lambda: q_range.forecast(asset))


@app.get("/api/quant/range/size")
def quant_range_size(asset: str = "NQ", equity: float = Query(gt=0), stop_pct: float = Query(50, gt=0, le=500),
                     contract: str | None = None, risk_pct: float | None = Query(None, gt=0)) -> JSONResponse:
    """Position size from the range forecast: stop = stop_pct % of the forecast range, size = risk / stop distance,
    cut to the limits in config/risk.yaml. One row for the 80% band's low, the median and the band's high."""
    quant_range(asset)  # fills the shared forecast cache; 404 or 502 on a bad asset or source
    fc = _cached(("quant", "range", asset.upper()), QUANT_TTL["range"], lambda: sanitize(q_range.forecast(asset)))
    try:
        return JSONResponse(sanitize(risk.range_size(fc, equity, stop_pct, contract, risk_pct)))
    except ValueError as e:
        raise HTTPException(422, str(e)) from e


@app.get("/api/quant/sectors")
def quant_sectors() -> JSONResponse:
    """IDX sector weights, contribution to the cap-weighted market return, share of its daily variance, the stocks that
    move the index most, beta and breadth by sector. Descriptive (vault: Sector Contribution)."""
    from lemma.quant import sectors as q_sectors

    return _quant(("sectors",), QUANT_TTL["range"], q_sectors.build)


@app.get("/api/quant/countries")
def quant_countries() -> JSONResponse:
    """Growth, inflation, jobs, debt and external balance for 173 economies (World Bank, annual)."""
    return _quant(("countries",), QUANT_TTL["countries"], q_countries.fetch)


@app.get("/api/quant/calendar")
def quant_calendar() -> JSONResponse:
    """This week's economic releases with forecast and previous values (Forex Factory weekly export)."""
    return _quant(("calendar",), QUANT_TTL["calendar"], q_calendar.fetch)


@app.get("/api/events")
def upcoming_events() -> dict[str, Any]:
    """The top bar's "Coming up": FOMC days, high-impact releases and speeches, manual entries (config/events.yaml).
    The calendar feed is the Quant one (same cache); if it fails the config events still come back, with `error`."""
    def read() -> tuple[list[dict[str, Any]], str | None]:
        try:
            return _cached(("quant", "calendar"), QUANT_TTL["calendar"], lambda: sanitize(q_calendar.fetch()))["events"], None
        except Exception as e:  # noqa: BLE001 — a dead calendar feed must not take the FOMC dates down with it
            return [], f"The calendar feed did not answer ({type(e).__name__})."

    # a failure is kept too: the top bar and the pop-up ask every 30 to 60 s, and each would wait out a dead feed again
    feed, error = _cached(("events-feed",), 300, read)
    try:
        cfg = market_events.load_config()
    except (OSError, ValueError) as e:
        raise HTTPException(500, "config/events.yaml could not be read.") from e
    return {"now": int(time.time()), "events": market_events.upcoming(feed, cfg), "error": error}


@app.get("/api/top-alerts")
def top_alerts_route(watch: bool = False) -> dict[str, Any]:
    """The pop-up with a ding: top releases in the next minutes and very large insider moves (top_alerts.py). `watch` keeps the
    on-chain feeds running while the app is in view; without it only what they already saw is read."""
    f = onchain_feed.feed()
    if watch:
        f.touch()
    now, seen = time.time(), f.state()
    return {"now": int(now), "items": top_alerts.releases(upcoming_events()["events"], market_events.load_config(), now)
            + top_alerts.insider(seen["btc"] + seen["eth"], seen["smart_events"], f.cfg, now)}


@app.get("/api/atlas")
def atlas_graph() -> dict[str, Any]:
    """The Brain Atlas: vault notes, decisions, bots, tools, strategies, DSL functions and feeds, with the links between
    them, in six regions. Rebuilt only when a source file changes."""
    from lemma import atlas

    return atlas.atlas()


# ── LSE Data live relay and the Quant "Models" pages: one router per page, each in its own module ──
from lemma.api import lab_corr, lab_crossvenue, lab_gamma, lab_garch, lab_kalman, lab_pca, live

for _router in (live.router, lab_garch.router, lab_pca.router, lab_corr.router, lab_kalman.router, lab_gamma.router,
                lab_crossvenue.router):
    app.include_router(_router)


class _UiFiles(StaticFiles):
    """The built UI. The page itself is checked with us on every load, or a browser could keep an old one that names files
    a later build no longer has; the files under assets/ carry their content's hash in the name, so they never change."""

    async def get_response(self, path: str, scope: Any) -> Any:
        res = await super().get_response(path, scope)
        hashed = path.replace("\\", "/").startswith("assets/") and res.status_code in (200, 304)
        res.headers["Cache-Control"] = "public, max-age=31536000, immutable" if hashed else "no-cache"
        return res


def mount_ui(application: FastAPI, dist: Path = UI_DIST) -> None:
    if (dist / "index.html").exists():
        application.mount("/", _UiFiles(directory=dist, html=True), name="ui")


mount_ui(app)
