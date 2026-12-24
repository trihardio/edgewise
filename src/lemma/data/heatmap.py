"""Market heatmap data: one tile per symbol, sized by market cap (stocks) or 24h volume (crypto).

Universes are files in config/universe/ that name their source (scripts/update_universe.py writes the
stock lists). Prices come from the same providers as the rest of the app: Yahoo Finance through
yfinance for US and IDX, Binance through ccxt for crypto.

Slow per-ticker facts (market cap, exchange, sector) are kept on disk for a day in
data/cache/heatmap/. The 1-day change is one batched download per market.
"""

from __future__ import annotations

import csv
import json
import logging
import threading
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pandas as pd
import yaml

from lemma.data import binance_budget

ROOT = Path(__file__).resolve().parents[3]
UNIVERSE = ROOT / "config" / "universe"
META_CACHE = ROOT / "data" / "cache" / "heatmap"
META_TTL = 86_400  # seconds: market cap, exchange and sector are refreshed once a day
RESPONSE_TTL = 900  # seconds a built map counts as fresh
MARKETS = ("us", "idx", "crypto", "forex", "commodity")
# Yahoo exchange codes → the TradingView prefixes the chart accepts
# The product list binance.com's markets page reads. Not part of Binance's documented API, so a
# failure here only loses the tag filter (the hand-kept list in crypto.yaml still applies).
BINANCE_PRODUCTS = ("https://www.binance.com/bapi/asset/v2/public/asset-service/product/get-products"
                    "?includeEtf=true")
YF_EXCHANGE = {"NMS": "NASDAQ", "NGM": "NASDAQ", "NCM": "NASDAQ", "NYQ": "NYSE", "ASE": "AMEX",
               "PCX": "ARCA", "BTS": "BATS"}

_locks = {m: threading.Lock() for m in MARKETS}  # one build per market at a time
_responses: dict[str, dict[str, Any]] = {}  # market → {built_at, data}; mirrored on disk
_refreshers: dict[str, threading.Thread] = {}


class HeatmapError(RuntimeError):
    """No usable data at all for a market (the caller answers 502)."""


# ── universes ────────────────────────────────────────────────
def load_universe(name: str) -> tuple[list[dict[str, str]], dict[str, str]]:
    """Rows of config/universe/<name>.csv plus its `# key: value` header (source, fetched, …)."""
    header: dict[str, str] = {}
    body: list[str] = []
    for line in (UNIVERSE / f"{name}.csv").read_text(encoding="utf-8").splitlines():
        if line.startswith("#"):
            key, _, value = line[1:].partition(":")
            header[key.strip()] = value.strip()
        elif line.strip():
            body.append(line)
    return list(csv.DictReader(body)), header


# ── providers (network; tests replace these three) ───────────
def fetch_meta(yf_symbols: list[str], with_sector: bool) -> dict[str, dict[str, Any]]:
    """Market cap and exchange per ticker (and Yahoo's sector when asked). One request per ticker."""
    import yfinance as yf

    def one(sym: str) -> tuple[str, dict[str, Any] | None]:
        try:
            t = yf.Ticker(sym)
            if with_sector:  # .info is the only place Yahoo gives a sector; it has the market cap too
                info = t.info
                cap, exch, sector = info.get("marketCap"), info.get("exchange"), info.get("sector")
            else:
                fast = t.fast_info
                cap, exch, sector = fast["marketCap"], fast["exchange"], None
            if not cap or cap <= 0:
                return sym, None
            return sym, {"market_cap": float(cap), "exchange": exch, "sector": sector}
        except Exception:  # noqa: BLE001 — one ticker failing must not sink the map
            return sym, None

    with ThreadPoolExecutor(max_workers=12) as pool:
        return {sym: meta for sym, meta in pool.map(one, yf_symbols) if meta}


def download(yf_symbols: list[str], **kw: Any) -> pd.DataFrame:
    """yf.download by ticker, 100 at a time: it starts a thread for every ticker, whatever `threads` says, and the S&P 500
    put about 500 more in the API for 40 seconds (2026-12-24)."""
    import yfinance as yf

    logging.getLogger("yfinance").setLevel(logging.CRITICAL)  # it logs every delisted ticker
    parts = [yf.download(yf_symbols[i:i + 100], group_by="ticker", progress=False, threads=True, **kw)
             for i in range(0, max(1, len(yf_symbols)), 100)]
    return parts[0] if len(parts) == 1 else pd.concat(parts, axis=1, sort=True)


def fetch_changes(yf_symbols: list[str]) -> dict[str, tuple[float, float | None]]:
    """(last close, previous close) per ticker from a batched daily download."""
    df = download(yf_symbols, period="7d", interval="1d", auto_adjust=True)
    out: dict[str, tuple[float, float | None]] = {}
    for sym in yf_symbols:
        try:
            close = df[sym]["Close"].dropna()
        except KeyError:
            continue
        if len(close):
            out[sym] = (float(close.iloc[-1]), float(close.iloc[-2]) if len(close) > 1 else None)
    return out


def fetch_binance_assets() -> dict[str, dict[str, Any]]:
    """Binance's own name and tags per base asset, e.g. {"NVDAB": {"name": "NVIDIA (bStocks)", "tags": ["bStocks"]}}."""
    req = urllib.request.Request(BINANCE_PRODUCTS, headers={"User-Agent": "terminal-heatmap/1.0"})
    with urllib.request.urlopen(req, timeout=15) as r:
        products = json.loads(r.read().decode("utf-8"))["data"]
    out: dict[str, dict[str, Any]] = {}
    for p in products:
        a = out.setdefault(p["b"], {"name": p.get("an") or p["b"], "tags": []})
        a["tags"] = sorted(set(a["tags"]) | {t for t in p.get("tags") or [] if t})
    if not out:
        raise ValueError("Binance's product list came back empty")
    return out


def fetch_binance_tickers() -> list[dict[str, Any]]:
    """Every active Binance spot ticker: base, quote, last, 24h change %, 24h quote volume, high, low."""
    import ccxt

    ex = ccxt.binance({"enableRateLimit": True})
    binance_budget.guard(ex)
    tickers = ex.fetch_tickers()
    out = []
    for sym, t in tickers.items():
        m = ex.markets.get(sym) or {}
        if not (m.get("spot") and m.get("active")):
            continue
        out.append({"base": m["base"], "quote": m["quote"], "last": t.get("last"),
                    "change_pct": t.get("percentage"), "quote_volume": t.get("quoteVolume"),
                    "high": t.get("high"), "low": t.get("low")})
    return out


# ── day cache for the slow fields ────────────────────────────
def _meta(market: str, yf_symbols: list[str], with_sector: bool) -> dict[str, dict[str, Any]]:
    path = META_CACHE / f"{market}-meta.json"
    cached: dict[str, dict[str, Any]] = {}
    try:
        saved = json.loads(path.read_text(encoding="utf-8"))
        if time.time() - saved["fetched_at"] < META_TTL:
            cached = saved["items"]
    except (OSError, ValueError, KeyError):
        pass
    wanted = [s for s in yf_symbols if s not in cached]  # an expired file refetches all; else only gaps
    if not wanted:
        return cached
    fresh = fetch_meta(wanted, with_sector)
    if not fresh:
        return cached
    items = {**cached, **fresh}
    # keep the original fetch time while it is still valid, so the whole file expires together
    fetched_at = saved["fetched_at"] if cached else time.time()
    META_CACHE.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps({"fetched_at": fetched_at, "items": items}), encoding="utf-8")
    tmp.replace(path)
    return items


def _binance_assets() -> dict[str, dict[str, Any]] | None:
    """Day-cached asset names and tags; on failure the last saved copy, or None if there never was one."""
    path = META_CACHE / "crypto-assets.json"
    try:
        saved = json.loads(path.read_text(encoding="utf-8"))
        saved = saved if isinstance(saved, dict) and "fetched_at" in saved and "items" in saved else None
    except (OSError, ValueError):
        saved = None
    if saved and time.time() - saved["fetched_at"] < META_TTL:
        return saved["items"]
    try:
        items = fetch_binance_assets()
    except Exception:  # noqa: BLE001 — an undocumented endpoint; the map still draws without it
        return saved["items"] if saved else None
    META_CACHE.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps({"fetched_at": time.time(), "items": items}), encoding="utf-8")
    tmp.replace(path)
    return items


# ── builders ─────────────────────────────────────────────────
def _stocks(market: str) -> dict[str, Any]:
    us = market == "us"
    rows, header = load_universe("sp500" if us else "lq45")
    # Yahoo writes share classes with a dash (BRK-B) and Jakarta listings with .JK
    yf_of = {r["symbol"]: r["symbol"].replace(".", "-") if us else f"{r['symbol']}.JK" for r in rows}
    meta = _meta(market, list(yf_of.values()), with_sector=not us)
    try:
        changes = fetch_changes(list(yf_of.values()))
    except Exception as e:  # noqa: BLE001 — sizes alone still draw a map; say the changes are missing
        changes, change_error = {}, str(e)[:120]
    else:
        change_error = None
    if not meta:
        raise HeatmapError("Yahoo Finance returned no market caps for this market.")

    groups: dict[str, list[dict[str, Any]]] = {}
    missing: list[str] = []
    for r in rows:
        code, m = r["symbol"], meta.get(yf_of[r["symbol"]])
        prefix = (YF_EXCHANGE.get((m or {}).get("exchange") or "", "US")) if us else "IDX"
        symbol = f"{prefix}:{code}"
        if m is None:
            missing.append(symbol)
            continue
        last, prev = changes.get(yf_of[code], (None, None))
        change = round(100 * (last / prev - 1), 2) if last is not None and prev else None
        sector = (r.get("sector") if us else m.get("sector")) or "Other"
        groups.setdefault(sector, []).append({"symbol": symbol, "ticker": code, "name": r["name"],
                                              "size": m["market_cap"], "change_pct": change, "last": last})
    notes = []
    if not us:
        notes.append("Sectors are Yahoo Finance's, not IDX-IC. The LQ45 list comes from Wikipedia "
                     f"(page last edited {header.get('source_updated', 'unknown')}) and can lag IDX's current review.")
    if change_error:
        notes.append(f"Prices could not be loaded ({change_error}), so tiles have no 1-day change.")
    return {
        "market": market, "size_by": "market_cap", "currency": "USD" if us else "IDR",
        "source": (f"Constituents: {header.get('list', 'index list')} from {header.get('source', 'config/universe')} "
                   f"(fetched {header.get('fetched', 'unknown')}). Market cap"
                   f"{'' if us else ' and sector'} and daily closes: Yahoo Finance."),
        "groups": _sorted(groups), "missing": missing, "note": " ".join(notes) or None,
    }


def _crypto() -> dict[str, Any]:
    cfg = yaml.safe_load((UNIVERSE / "crypto.yaml").read_text(encoding="utf-8"))
    quote, top_n = cfg["quote"], int(cfg["top_n"])
    excluded = set(cfg["exclude_bases"]) | set(cfg["non_crypto_bases"])
    suffixes, excluded_tags = tuple(cfg["leveraged_suffixes"]), set(cfg["exclude_tags"])
    try:
        tickers = [t for t in fetch_binance_tickers() if t["quote"] == quote]
    except Exception as e:
        raise HeatmapError(f"Binance did not answer ({str(e)[:120]}).") from e
    bases = {t["base"] for t in tickers}
    assets = _binance_assets() or {}

    def tagged(base: str) -> bool:  # Binance itself says it is a stock, a commodity or a stablecoin
        return bool(excluded_tags & set(assets.get(base, {}).get("tags", ())))

    def leveraged(base: str) -> bool:
        return any(base.endswith(s) and base[: -len(s)] in bases for s in suffixes)

    def pegged(t: dict[str, Any]) -> bool:
        return bool(t["high"] and t["low"]) and abs(t["high"] - 1) < 0.01 and abs(t["low"] - 1) < 0.01

    items = [t for t in tickers
             if t["quote_volume"] and t["last"] and t["base"] not in excluded
             and not leveraged(t["base"]) and not pegged(t) and not tagged(t["base"])]
    items.sort(key=lambda t: t["quote_volume"], reverse=True)
    if not items:
        raise HeatmapError("Binance returned no USDT spot pairs with volume.")
    tiles = [{"symbol": f"BINANCE:{t['base']}{quote}", "ticker": t["base"],
              "name": assets.get(t["base"], {}).get("name") or t["base"],
              "size": float(t["quote_volume"]),
              "change_pct": round(float(t["change_pct"]), 2) if t["change_pct"] is not None else None,
              "last": float(t["last"])} for t in items[:top_n]]
    return {
        "market": "crypto", "size_by": "volume", "currency": quote,
        "source": (f"The {top_n} most traded Binance {quote} spot pairs by 24-hour volume, read through ccxt. "
                   "Tokenised stocks, commodity-backed tokens, stablecoins and leveraged tokens are left out, "
                   "using Binance's own asset tags and config/universe/crypto.yaml."),
        "groups": [{"name": "Crypto", "items": tiles}], "missing": [],
        "note": "Tiles are sized by 24-hour traded volume, not market cap; the change is the rolling 24 hours."
                + ("" if assets else " Binance's asset tags could not be read, so a tokenised stock or gold "
                                     "token missing from config/universe/crypto.yaml may show up."),
    }


def _macro(market: str) -> dict[str, Any]:
    """Forex or commodity futures: equal tiles (no cap or volume feed), coloured by the daily change in Yahoo closes."""
    from lemma.data import instruments

    rows = instruments.rows(market)
    try:
        changes = fetch_changes([r["yahoo"] for r in rows])
    except Exception as e:
        raise HeatmapError(f"Yahoo Finance did not answer ({str(e)[:120]}).") from e
    groups: dict[str, list[dict[str, Any]]] = {}
    missing: list[str] = []
    for r in rows:
        last, prev = changes.get(r["yahoo"], (None, None))
        if last is None:
            missing.append(r["symbol"])
            continue
        groups.setdefault(r["group"], []).append({
            "symbol": r["symbol"], "ticker": r["symbol"].partition(":")[2], "name": r["name"], "size": 1,
            "change_pct": round(100 * (last / prev - 1), 2) if prev else None, "last": last})
    if not groups:
        raise HeatmapError("Yahoo Finance returned no prices for this market.")
    order = list(dict.fromkeys(r["group"] for r in rows))  # the file's group order
    note = ("Tiles are equal size and coloured by the daily change. " +
            ("Front-month continuous futures: a contract roll shows as a gap in the change." if market == "commodity"
             else "Yahoo gives no volume for forex."))
    return {"market": market, "size_by": "equal", "currency": "USD",
            "source": f"Instruments: config/universe/{instruments.FILES[market]}. Daily closes: Yahoo Finance.",
            "groups": [{"name": g, "items": groups[g]} for g in order if g in groups],
            "missing": missing, "note": note}


def _sorted(groups: dict[str, list[dict[str, Any]]]) -> list[dict[str, Any]]:
    """Biggest sector first, biggest tile first inside it."""
    out = [{"name": name, "items": sorted(items, key=lambda i: i["size"], reverse=True)}
           for name, items in groups.items()]
    return sorted(out, key=lambda g: sum(i["size"] for i in g["items"]), reverse=True)


def build(market: str) -> dict[str, Any]:
    """The full heatmap payload for `us`, `idx`, `crypto`, `forex` or `commodity`. Raises HeatmapError when nothing loads."""
    if market not in MARKETS:
        raise ValueError(f"Market must be one of {', '.join(MARKETS)}.")
    with _locks[market]:
        data = (_crypto() if market == "crypto" else _macro(market) if market in ("forex", "commodity")
                else _stocks(market))
    return {"market": data.pop("market"), "as_of": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"), **data}


# ── serving: fresh for 15 minutes, then stale-while-revalidate ──
def _saved(market: str) -> dict[str, Any] | None:
    if market not in _responses:
        try:  # survives a restart: the S&P 500 map takes over a minute to build from nothing
            _responses[market] = json.loads((META_CACHE / f"{market}-response.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None
    return _responses[market]


def _rebuild(market: str) -> dict[str, Any]:
    data = build(market)
    _responses[market] = saved = {"built_at": time.time(), "data": data}
    META_CACHE.mkdir(parents=True, exist_ok=True)
    tmp = META_CACHE / f"{market}-response.tmp"
    tmp.write_text(json.dumps(saved), encoding="utf-8")
    tmp.replace(META_CACHE / f"{market}-response.json")
    return data


def get(market: str) -> dict[str, Any]:
    """What the route serves. A map younger than 15 minutes is returned as is. An older one is
    returned at once with `refreshing: true` while a new one is built in the background, so only
    the very first call for a market ever waits for the providers."""
    if market not in MARKETS:
        raise ValueError(f"Market must be one of {', '.join(MARKETS)}.")
    saved = _saved(market)
    if saved and time.time() - saved["built_at"] < RESPONSE_TTL:
        return {**saved["data"], "refreshing": False}
    if saved:
        running = _refreshers.get(market)
        if running is None or not running.is_alive():
            def refresh() -> None:
                try:
                    _rebuild(market)
                except Exception:
                    logging.getLogger(__name__).warning("heatmap refresh failed for %s", market, exc_info=True)
            _refreshers[market] = threading.Thread(target=refresh, name=f"heatmap-{market}", daemon=True)
            _refreshers[market].start()
        return {**saved["data"], "refreshing": True}
    return {**_rebuild(market), "refreshing": False}
