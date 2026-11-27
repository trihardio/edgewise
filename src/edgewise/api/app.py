"""Terminal API for the UI. Contract: docs/api.md. No route places an order.

Routes are plain `def`: FastAPI runs them in its threadpool, so blocking data calls are fine.
"""

import contextlib
import importlib.util
import json
import re
import subprocess
import threading
import time
import uuid
from collections.abc import Callable, Iterator
from concurrent.futures import ThreadPoolExecutor
from contextlib import suppress
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import numpy as np
import pandas as pd
import yaml
from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from edgewise import events as market_events
from edgewise.backtest import batch as batch_runner
from edgewise.backtest import engine, grade, montecarlo, service
from edgewise.backtest import improve as improver
from edgewise.brief import build as brief_build
from edgewise.brief import daily as brief_daily
from edgewise.core import agent_files, claude_cli, usage
from edgewise.core.jsonsafe import sanitize
from edgewise.core.registry import Registry
from edgewise.data import heatmap, movers, news, snapshot, symbol_details, symbols
from edgewise.data import liquidations as liq
from edgewise.data.instruments import MARKET_OF_PREFIX
from edgewise.data.market import CEX, US_EXCHANGES, DataError, load_ohlcv
from edgewise.portfolio import risk
from edgewise.quant import calendar as q_calendar
from edgewise.quant import cot as q_cot
from edgewise.quant import countries as q_countries
from edgewise.quant import data as q_data
from edgewise.quant import diagnostics as q_diag
from edgewise.quant import gex as q_gex
from edgewise.quant import macro as q_macro
from edgewise.quant import range as q_range
from edgewise.quant import rates as q_rates
from edgewise.quant import stats as q_stats
from edgewise.quant import stochastic as q_stoch
from edgewise.quant import vix as q_vix
from edgewise.quant import vol as q_vol
from edgewise.research import pack as research_pack
from edgewise.research import structure_map
from edgewise.screener import ScreenerError
from edgewise.screener import crypto as screener_crypto
from edgewise.screener import stocks as screener_stocks
from edgewise.strategies import catalog, targets
from edgewise.strategies.spec import load_spec, spec_params

ROOT = Path(__file__).resolve().parents[3]
UI_DIST = ROOT / "ui" / "dist"
# the chart's intervals, TradingView's row (Rassam, 2026-11-27): 1m 3m 5m 15m 30m 1h 2h 3h 4h D W
TIMEFRAMES = {"1m": 60, "3m": 180, "5m": 300, "15m": 900, "30m": 1_800, "1h": 3_600, "2h": 7_200, "3h": 10_800,
              "4h": 14_400, "1d": 86_400, "1w": 604_800}
# yfinance only serves this much intraday history, whatever start we ask for. 1m: the last 30 days, at most 8 days
# per request, so stocks get the last 7 days of 1m and 3m bars (3m is built from 1m) and no older pages.
YF_MAX_DAYS = {"1m": 7, "3m": 7, "5m": 59, "15m": 59, "30m": 59, "1h": 729, "2h": 729, "3h": 729, "4h": 729}
SYMBOL_RE = re.compile(r"[A-Za-z0-9]+:[A-Za-z0-9._/=^!-]+")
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
_cache: dict[Any, tuple[float, Any]] = {}
_cache_lock = threading.Lock()


def _cached(key: Any, ttl: float, fn: Callable[[], Any]) -> Any:
    """In-process TTL cache. Errors are not cached. Not single-flight: concurrent misses both fetch."""
    with _cache_lock:
        hit = _cache.get(key)
        if hit and time.monotonic() - hit[0] < ttl:
            return hit[1]
    value = fn()
    with _cache_lock:
        if len(_cache) >= 256:  # shortcut: wipe instead of LRU, fine for one user
            _cache.clear()
        _cache[key] = (time.monotonic(), value)
    return value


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
        start = max(start, now - timedelta(days=YF_MAX_DAYS[tf]))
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
def structure_map_route(symbol: str, tf: str = "1d", bars: int = Query(1000, ge=60, le=2000)) -> JSONResponse:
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


def _quote(symbol: str) -> dict[str, Any]:
    def fetch() -> dict[str, Any]:
        _source(symbol)
        start = None if symbol.upper().startswith("SYNTH:") else \
            (datetime.now(UTC) - timedelta(days=15)).strftime("%Y-%m-%d")
        close = _load(symbol, "1d", start)["close"]
        last = float(close.iloc[-1])
        prev = float(close.iloc[-2]) if len(close) > 1 else None
        change = last - prev if prev is not None else None
        return sanitize({"symbol": symbol, "last": last, "prev_close": prev, "change": change,
                         "change_pct": round(100 * change / prev, 4) if prev else None,
                         "t": close.index[-1], "error": None})

    try:
        return _cached(("quote", symbol), QUOTES_TTL, fetch)
    except Exception as e:  # noqa: BLE001 — one bad symbol must not fail the rest
        return {"symbol": symbol, "last": None, "prev_close": None, "change": None,
                "change_pct": None, "t": None, "error": str(getattr(e, "detail", e))[:300]}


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
@app.get("/api/strategies")
def strategies() -> JSONResponse:
    return JSONResponse(sanitize({"strategies": catalog.catalog()}))  # summary, vault note, versions, newest result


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
    return {"jobs": batch_runner.list_jobs(limit, spec)}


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
    from edgewise.strategies import explain

    path = _spec_path(spec)
    try:
        return JSONResponse(sanitize(explain.explain(path)))
    except yaml.YAMLError as e:
        raise HTTPException(400, f"Could not read {path.name}: {e}") from e


@app.put("/api/strategies/source")
def put_strategy_source(body: SourceIn) -> dict[str, Any]:
    """Replace a strategy file's text (rename = a new `name:`). Refused with 400 and the reasons unless it parses, loads
    and every rule evaluates on synthetic bars, and its name is not taken; the old text is backed up first."""
    from edgewise.strategies import editor

    try:
        return editor.save(_spec_path(body.spec), body.text)
    except editor.EditError as e:
        raise HTTPException(400, {"message": "The strategy was not saved.", "errors": e.problems}) from e


@app.delete("/api/strategies")
def delete_strategy(spec: str = Query(..., min_length=1, max_length=300)) -> dict[str, Any]:
    """Move a strategy file to data/cache/strategy-trash/ (nothing is erased); it leaves the Tester, Screener and grades."""
    from edgewise.strategies import editor

    return editor.delete(_spec_path(spec))


@app.get("/api/strategies/archive")
def strategy_archive() -> dict[str, Any]:
    """Deleted strategies still in data/cache/strategy-trash/, newest first, with why a restore would be refused now."""
    from edgewise.strategies import editor

    return {"archive": editor.archive()}


class RestoreIn(BaseModel):
    file: str = Field(min_length=1, max_length=200)


@app.post("/api/strategies/restore")
def restore_strategy(body: RestoreIn) -> dict[str, Any]:
    """Put an archived strategy back at its old path, with its target rules; 400 with the reasons when it cannot."""
    from edgewise.strategies import editor

    try:
        return editor.restore(body.file)
    except editor.EditError as e:
        raise HTTPException(400, {"message": "The strategy was not restored.", "errors": e.problems}) from e


@app.get("/api/strategies/grades")
def strategy_grades_route() -> JSONResponse:
    """A to F per strategy from its saved real-data backtests (synthetic left out), best first."""
    return JSONResponse(sanitize({"grades": grade.strategy_grades()}))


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
    except ValueError as e:
        raise HTTPException(422, str(e)) from e
    return JSONResponse(sanitize(out))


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
    return {"bots": [{"id": b.id, "name": b.name, "role": b.role, "model": b.model, "steps": _steps(b.workflow),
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


@app.post("/api/bots/{bot_id}/stream")
def stream_bot_run(bot_id: str, body: BotRun) -> StreamingResponse:
    """Like /run, but answers as a stream of JSON lines while the bot works: start, step, step_done, think, say, then result
    (or error). The Desk draws its live view from these. Closing the connection stops the run."""
    bot = Registry.load().bots.get(bot_id)
    if bot is None or not bot.enabled:
        raise HTTPException(404, f"Unknown bot '{bot_id[:40]}'. See GET /api/bots for the list.")

    def lines() -> Iterator[str]:
        events = claude_cli.stream_bot(bot_id, body.task.strip(), report=True)
        try:
            for ev in events:
                yield json.dumps(sanitize(ev)) + "\n"
        except Exception as e:  # noqa: BLE001 - the stream must end with an event the UI can show, never a silent cut
            msg = f"The run broke on the server ({type(e).__name__}: {str(e)[:200]}). The backend log has the details."
            yield json.dumps({"type": "error", "status": 500, "message": msg}) + "\n"
        finally:
            events.close()  # a closed connection must stop the Claude process

    return StreamingResponse(lines(), media_type="application/x-ndjson", headers={"Cache-Control": "no-store"})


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
def screener_route(group: str = "crypto", venue: str = "binance") -> JSONResponse:
    """The Screener screen's table: crypto perpetuals per venue, or IDX / US stocks. Free data only."""
    if group not in ("idx", "us", "crypto"):
        raise HTTPException(422, "Group must be idx, us or crypto.")
    if group == "crypto" and venue not in screener_crypto.VENUES:
        raise HTTPException(422, f"Venue must be one of {', '.join(screener_crypto.VENUES)}.")
    try:
        data = screener_crypto.table(venue) if group == "crypto" else screener_stocks.table(group)
    except ScreenerError as e:
        where = venue.title() if group == "crypto" else group.upper()
        raise HTTPException(502, f"The {where} screener could not be loaded: {e} Try again in a minute.") from e
    filters = (_yaml("screener").get("quick_filters") or {}).get("crypto" if group == "crypto" else "stocks", [])
    return JSONResponse(sanitize({**data, "group": group, "quick_filters": filters}))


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


@app.get("/api/stock/analysis")
def stock_analysis_route(symbol: str, refresh: bool = False) -> JSONResponse:
    """Everything the Brief's "Stock analysis" tab shows for one IDX stock: verdict and key insights first, then the
    exchange's own session figures, performance, foreign flow, strategy setups, the research pack, company, ownership,
    financials and corporate actions. Free data, no AI. Kept 5 minutes in memory; `refresh=1` rebuilds."""
    from edgewise.research import stock

    try:
        key = stock.ticker_of(symbol)
    except DataError as e:
        raise HTTPException(422, str(e)) from e
    hit = _stock_hits.get(key)
    if not refresh and hit and time.time() - hit[0] < 300:
        return JSONResponse(hit[1])
    try:
        stock.write(symbol)
    except DataError as e:
        raise HTTPException(404, str(e)) from e
    except Exception as e:  # the exchange's pages and Yahoo fail in many ways; say which
        raise HTTPException(502, f"No stock analysis for {symbol}: {e}") from e
    out = stock.saved(symbol) or {}
    _stock_hits[key] = (time.time(), out)
    return JSONResponse(out)


@app.get("/api/stock/list")
def stock_list_route() -> JSONResponse:
    """Every IDX stock code in the exchange files Edgewise has cached, with its name: the Stock analysis picker."""
    from edgewise.research import stock

    ctx = stock.context()
    last = ctx.p["raw_close"].iloc[-1]
    return JSONResponse(sanitize({"stocks": [{"ticker": t, "name": ctx.names.get(t, "")} for t in sorted(last.dropna().index)]}))


# ── routes: IDX end-of-day brief ─────────────────────────────
@contextlib.asynccontextmanager
async def _lifespan(_app: FastAPI):  # starts the thread that writes each day's brief after the close
    brief_daily.start()
    q_vol.start_watch()  # keeps a saved volatility surface for the hours Yahoo has no option quotes
    q_gex.start_watch()  # same for dealer gamma: Yahoo blanks open interest outside US hours
    yield


app.router.lifespan_context = _lifespan  # this FastAPI has no startup hooks; the router's lifespan is the supported way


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
                            "No brief saved yet. Build one with refresh=1 or `python -m edgewise brief --update`.")
    if b.get("night_known") is None:  # the US session after this brief may have finished since it was written
        b["night_known"] = brief_daily.morning(b["date"])
    b["dates"] = sorted((p.stem for p in brief_build.BRIEFS.glob("20*.json")), reverse=True)[:60]
    return JSONResponse(b)


@app.get("/api/brief/call")
def brief_call() -> JSONResponse:
    """The IHSG direction call (next session, the one after, five sessions) from brief/predict.py: evening and morning
    probabilities, what drove them, and the out-of-sample record with its Monte Carlo interval. Recomputed from the
    newest finished bars, so the morning call appears once the US session has closed. No AI."""
    from edgewise.brief import predict

    return _quant(("brief-call",), 900, predict.call_view)


@app.get("/api/brief/simulation")
def brief_simulation(days: int = Query(21, ge=5, le=63)) -> JSONResponse:
    """Monte Carlo simulation of the IHSG for the next `days` sessions (filtered historical simulation, 5,000 paths):
    percentile bands, odds of an up close by horizon, odds of touching -5%, -10% and +5%, sample paths, and how the
    same simulation's 5-day bands held when rerun at 79 past dates since 2020."""
    from edgewise.brief import predict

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
    # loaded by path on each call; move it into edgewise.core if a third caller appears.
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


@app.get("/api/quant/returns")
def quant_returns() -> JSONResponse:
    """Every Quant asset's change over six horizons. An asset Yahoo fails on keeps its row, with null returns."""
    def one(item: tuple[str, tuple[str, str]]) -> dict[str, Any]:
        k, (name, yahoo) = item
        try:
            close = q_data.closes(yahoo)
            return {"key": k, "name": name, "asof": close.index[-1].date().isoformat(),
                    "returns": q_stats.horizon_returns(close)}
        except Exception:  # noqa: BLE001 - reported as a row without numbers
            return {"key": k, "name": name, "asof": None, "returns": None}

    def build() -> dict[str, Any]:
        with ThreadPoolExecutor(max_workers=8) as pool:
            rows = list(pool.map(one, ((k, q_data.ASSETS[k]) for k in q_data.RETURNS)))
        if not any(r["returns"] for r in rows):
            raise DataError("Yahoo returned no daily bars for any asset.")
        return {"horizons": list(q_stats.HORIZONS), "rows": rows}

    return _quant(("returns",), QUANT_TTL["prices"], build)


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
    from edgewise.quant import sectors as q_sectors

    return _quant(("sectors",), QUANT_TTL["range"], q_sectors.build)


@app.get("/api/quant/countries")
def quant_countries() -> JSONResponse:
    """Growth, inflation, jobs, debt and external balance for 23 economies (World Bank, annual)."""
    return _quant(("countries",), QUANT_TTL["countries"], q_countries.fetch)


@app.get("/api/quant/calendar")
def quant_calendar() -> JSONResponse:
    """This week's economic releases with forecast and previous values (Forex Factory weekly export)."""
    return _quant(("calendar",), QUANT_TTL["calendar"], q_calendar.fetch)


@app.get("/api/events")
def upcoming_events() -> dict[str, Any]:
    """The top bar's "Coming up": FOMC days, high-impact releases and speeches, manual entries (config/events.yaml).
    The calendar feed is the Quant one (same cache); if it fails the config events still come back, with `error`."""
    try:
        feed = _cached(("quant", "calendar"), QUANT_TTL["calendar"], lambda: sanitize(q_calendar.fetch()))["events"]
        error = None
    except Exception as e:  # noqa: BLE001 — a dead calendar feed must not take the FOMC dates down with it
        feed, error = [], f"The calendar feed did not answer ({type(e).__name__})."
    try:
        cfg = market_events.load_config()
    except (OSError, ValueError) as e:
        raise HTTPException(500, "config/events.yaml could not be read.") from e
    return {"now": int(time.time()), "events": market_events.upcoming(feed, cfg), "error": error}


@app.get("/api/atlas")
def atlas_graph() -> dict[str, Any]:
    """The Brain Atlas: vault notes, decisions, bots, tools, strategies, DSL functions and feeds, with the links between
    them, in six regions. Rebuilt only when a source file changes."""
    from edgewise import atlas

    return atlas.atlas()


def mount_ui(application: FastAPI, dist: Path = UI_DIST) -> None:
    if (dist / "index.html").exists():
        application.mount("/", StaticFiles(directory=dist, html=True), name="ui")


mount_ui(app)
