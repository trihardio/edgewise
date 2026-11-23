"""Terminal API for the UI. Contract: docs/api.md. No route places an order.

Routes are plain `def`: FastAPI runs them in its threadpool, so blocking data calls are fine.
"""

import importlib.util
import json
import re
import subprocess
import threading
import time
from collections.abc import Callable, Iterator
from concurrent.futures import ThreadPoolExecutor
from contextlib import suppress
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pandas as pd
import yaml
from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from edgewise.backtest import engine, montecarlo, service
from edgewise.core import agent_files, claude_cli, usage
from edgewise.core.jsonsafe import sanitize
from edgewise.core.registry import Registry
from edgewise.data import heatmap, movers, news, snapshot, symbols
from edgewise.data.market import CEX, US_EXCHANGES, DataError, load_ohlcv
from edgewise.portfolio import risk
from edgewise.screener import ScreenerError
from edgewise.screener import crypto as screener_crypto
from edgewise.screener import stocks as screener_stocks
from edgewise.strategies.spec import load_spec

ROOT = Path(__file__).resolve().parents[3]
UI_DIST = ROOT / "ui" / "dist"
TIMEFRAMES = {"15m": 900, "1h": 3_600, "4h": 14_400, "1d": 86_400, "1w": 604_800}
# yfinance only serves this much intraday history, whatever start we ask for
YF_MAX_DAYS = {"15m": 59, "1h": 729, "4h": 729}
SYMBOL_RE = re.compile(r"[A-Za-z0-9]+:[A-Za-z0-9._/=^-]+")
DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")
TF_RE = re.compile(r"\d{1,3}[mhdw]")
CANDLES_TTL, QUOTES_TTL, MAX_QUOTE_SYMBOLS = 30, 60, 50
SPARK_TTL = 300  # the line moves slowly; 15m bars
NO_BARS = pd.DataFrame(columns=["open", "high", "low", "close", "volume"])

app = FastAPI(title="Edgewise")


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
        if prefix == "IDX" or prefix in US_EXCHANGES:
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
    for market, prefix in (("idx", "IDX"), ("us", "US"), ("crypto", "BINANCE")):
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
                        "lot_size": markets[k].get("lot_size", 0)} for k in ("idx", "us", "crypto")},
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
def strategies() -> dict[str, Any]:
    rows = []
    for p in sorted((ROOT / "strategies").rglob("*.yaml")):
        if p.name.startswith("_"):
            continue
        with suppress(Exception):  # one broken file must not hide the rest
            s = load_spec(p)
            rows.append({"path": p.relative_to(ROOT).as_posix(), "name": s.name, "market": s.market,
                         "symbols": s.symbols, "timeframe": s.timeframe, "status": s.status})
    return {"strategies": rows}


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


@app.get("/api/backtests/{bt_id}")
def get_backtest(bt_id: str) -> JSONResponse:
    result = service.read_result(bt_id)
    if result is None:
        raise HTTPException(404, f"No saved backtest with id '{bt_id[:80]}'.")
    return JSONResponse(result)


@app.get("/api/backtests/{bt_id}/monte-carlo")
def backtest_monte_carlo(bt_id: str, scope: str = Query("oos", pattern="^(oos|all)$"),
                         runs: int = Query(montecarlo.RUNS, ge=200, le=10_000)) -> JSONResponse:
    """Bootstrap of a saved result's trades (out-of-sample by default, the set the gate judges)."""
    result = service.read_result(bt_id)
    if result is None:
        raise HTTPException(404, f"No saved backtest with id '{bt_id[:80]}'.")
    cut = result.get("cut")
    trades = sorted(result.get("trades") or [], key=lambda t: t.get("entry_time") or 0)
    if scope == "oos":
        trades = [t for t in trades if cut is not None and (t.get("entry_time") or 0) >= cut]
    r = [float(t["r"]) for t in trades if isinstance(t.get("r"), int | float)]
    risk_pct, risk_from = 1.0, None  # None: the spec could not be read, so the default 1% is used
    with suppress(Exception):  # a moved or broken spec must not hide a saved result
        risk_pct = float(load_spec(ROOT / result["spec"]).risk.get("risk_per_trade_pct", 1.0))
        risk_from = result["spec"]
    limits = _yaml("risk")
    gates, account = limits.get("backtest_gates", {}), limits.get("account", {})
    limit = float(gates.get("monte_carlo_dd95_max_pct", 35))
    levels = [(label, float(v)) for label, v in (("Drawdown halt", account.get("drawdown_halt_pct")),
                                                 ("Backtest gate", gates.get("max_drawdown_pct")),
                                                 ("Monte Carlo limit", limit)) if v is not None]
    out = montecarlo.visual(r, risk_pct, limit, runs=runs, levels=levels)
    out.update(scope=scope, risk_from=risk_from, synthetic=result.get("synthetic", False))
    return JSONResponse(sanitize(out))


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


@app.get("/api/bots")
def bots() -> dict[str, Any]:
    return {"bots": [{"id": b.id, "name": b.name, "role": b.role,
                      "subagents": [{"name": n, "description": s.description}
                                    for n, s in [*b.subagents.items(), *b.borrowed.items()]]}
                     for b in Registry.load().bots.values() if b.enabled]}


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
        finally:
            events.close()  # a closed connection must stop the Claude process

    return StreamingResponse(lines(), media_type="application/x-ndjson", headers={"Cache-Control": "no-store"})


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


@app.get("/api/news/{group}")
def news_route(group: str, limit: int = Query(60, ge=1, le=200)) -> JSONResponse:
    """Free headlines for us | idx | crypto (config/news.yaml), cached 60 s per group; no AI, so no tokens."""
    if group not in news.GROUPS:
        raise HTTPException(404, f"Unknown news group '{group[:20]}'. Use us, idx or crypto.")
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
def mount_ui(application: FastAPI, dist: Path = UI_DIST) -> None:
    if (dist / "index.html").exists():
        application.mount("/", StaticFiles(directory=dist, html=True), name="ui")


mount_ui(app)
