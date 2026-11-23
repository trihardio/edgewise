"""Biggest USDT spot movers on Binance over the last hour, for the ticker tape. Public REST, no key.

Weights checked against https://developers.binance.com/docs/binance-spot-api-docs/rest-api/market-data-endpoints:
  1. GET /api/v3/exchangeInfo (IP weight 20), kept for a day: the USDT pairs whose status is TRADING.
  2. GET /api/v3/ticker/24hr with no symbol (weight 80): the TOP_N pairs by 24h quote volume.
  3. GET /api/v3/ticker?windowSize=1h&type=FULL&symbols=[...] (weight 4 per symbol, capped at 200 per
     request above 50 symbols, so chunks of 100): the 1h rolling change. FULL, because MINI omits
     priceChangePercent.
About 480 weight a minute per refresh, against Binance's 6000 a minute.
"""
from __future__ import annotations

import json
import re
import threading
import time
import urllib.parse
import urllib.request
from datetime import UTC, datetime
from typing import Any

import yaml

BASE = "https://api.binance.com/api/v3"
TOP_N = 150
CHUNK = 100  # the most symbols one rolling-window request may name
RESPONSE_TTL = 60  # seconds a fetched list counts as fresh
SYMBOLS_TTL = 86_400
STABLE_BASES = frozenset({"USDC", "FDUSD", "TUSD", "USDP", "DAI", "EUR", "AEUR", "PAXG", "XAUT"})
LEVERAGED_SUFFIXES = ("UP", "DOWN", "BULL", "BEAR")  # Binance leveraged tokens, e.g. BTCUPUSDT
SYMBOL_OK = re.compile(r"[A-Z0-9._-]{1,50}")


class MoversError(RuntimeError):
    """No usable data from Binance (the route answers 502 when there is no last good response)."""


_lock = threading.Lock()  # one fetch at a time: concurrent callers wait, then share its result
_good: dict[str, Any] | None = None  # {"as_of", "movers"}: the full ranked list of the last good fetch
_good_at = 0.0
_symbols: dict[str, str] | None = None  # USDT symbol -> base asset
_symbols_at = 0.0


def _get(path: str, **params: Any) -> Any:
    url = f"{BASE}/{path}"
    if params:
        url += "?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Edgewise"}), timeout=10) as r:
        return json.load(r)


def _usdt_symbols() -> dict[str, str]:
    global _symbols, _symbols_at
    if _symbols is None or time.monotonic() - _symbols_at >= SYMBOLS_TTL:
        info = _get("exchangeInfo")
        _symbols = {s["symbol"]: s["baseAsset"] for s in info["symbols"]
                    if s.get("status") == "TRADING" and s.get("quoteAsset") == "USDT"}
        _symbols_at = time.monotonic()
    return _symbols


def _not_crypto() -> tuple[set[str], set[str]]:
    """Bases to drop, shared with the heatmap: config/universe/crypto.yaml lists + Binance's own asset tags
    (bStocks, tCommodities, stablecoin), day-cached by the heatmap module. Missing pieces just drop less."""
    try:
        from edgewise.data import heatmap
        cfg = yaml.safe_load((heatmap.UNIVERSE / "crypto.yaml").read_text(encoding="utf-8"))
        listed = set(cfg.get("exclude_bases") or []) | set(cfg.get("non_crypto_bases") or [])
        tags = set(cfg.get("exclude_tags") or [])
        assets = heatmap._binance_assets() or {}
        tagged = {b for b, a in assets.items() if tags & set(a.get("tags") or ())}
        return listed, tagged
    except Exception:  # noqa: BLE001
        return set(), set()


def _fetch() -> list[dict[str, Any]]:
    symbols = _usdt_symbols()
    tickers = _get("ticker/24hr")
    listed, tagged = _not_crypto()
    drop = STABLE_BASES | listed | tagged
    # ASCII only: Binance rejects a whole `symbols` list that holds a non-ASCII name (e.g. 牛来USDT) with 400
    keep = [t for t in tickers
            if t["symbol"] in symbols and symbols[t["symbol"]] not in drop
            and not symbols[t["symbol"]].endswith(LEVERAGED_SUFFIXES) and SYMBOL_OK.fullmatch(t["symbol"])]
    keep.sort(key=lambda t: float(t["quoteVolume"]), reverse=True)
    picked = [t["symbol"] for t in keep[:TOP_N]]
    rows: list[dict[str, Any]] = []
    for i in range(0, len(picked), CHUNK):
        chunk = json.dumps(picked[i:i + CHUNK], separators=(",", ":"))
        rows += _get("ticker", windowSize="1h", type="FULL", symbols=chunk)
    movers = [{"symbol": f"BINANCE:{r['symbol']}", "ticker": r["symbol"],
               "change_pct": float(r["priceChangePercent"]), "last": float(r["lastPrice"])}
              for r in rows]
    movers.sort(key=lambda m: abs(m["change_pct"]), reverse=True)
    return movers


def get(limit: int = 20) -> dict[str, Any]:
    """The top `limit` movers by absolute 1h change. Cached 60 s; on error, the last good list with stale=True."""
    global _good, _good_at
    with _lock:
        stale = False
        if _good is None or time.monotonic() - _good_at >= RESPONSE_TTL:
            try:
                _good = {"as_of": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"), "movers": _fetch()}
                _good_at = time.monotonic()
            except Exception as e:  # provider boundary: any failure falls back to the last good list
                if _good is None:
                    raise MoversError(f"Binance market data is unavailable ({type(e).__name__}: {str(e)[:120]}). "
                                      "Try again in a minute.") from e
                stale = True
                _good_at = time.monotonic()  # retry at most once a minute while Binance is down
        return {"as_of": _good["as_of"], "window": "1h", "source": "Binance spot, rolling 1h", "stale": stale,
                "movers": _good["movers"][:limit]}
