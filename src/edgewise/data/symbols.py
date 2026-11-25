"""Symbol search for the UI, from free lists only: USDT spot pairs and USDT perpetuals (TradingView's `.P`) on
Binance and Bybit (each venue's public market list via ccxt, with Binance's coin names), LQ45 for IDX and the S&P 500
for US (config/universe), plus the configured watchlists. A symbol outside these lists can still be typed in full
(e.g. IDX:ADRO); the UI offers it "as typed"."""

from __future__ import annotations

import contextlib
import re
import time
from typing import Any

from edgewise.data import heatmap, instruments, market

CATALOG_TTL, RETRY = 86_400, 300  # a venue that failed to list is retried after 5 minutes, not on every keystroke
VENUES = {"BINANCE": "binance", "BYBIT": "bybit"}
PREFIX_MARKET = {"IDX": "idx", "US": "us", "NASDAQ": "us", "NYSE": "us", "AMEX": "us", "BINANCE": "crypto",
                 "BYBIT": "crypto"} | instruments.MARKET_OF_PREFIX
_catalog: list[dict[str, str]] | None = None
_catalog_at = 0.0


def _build() -> list[dict[str, str]]:
    out = [{"symbol": f"IDX:{r['symbol']}", "ticker": r["symbol"], "name": r["name"], "market": "idx"}
           for r in heatmap.load_universe("lq45")[0]]
    out += [{"symbol": f"US:{r['symbol']}", "ticker": r["symbol"], "name": r["name"], "market": "us"}
            for r in heatmap.load_universe("sp500")[0]]
    out += [{"symbol": r["symbol"], "ticker": r["symbol"].partition(":")[2], "name": r["name"], "market": m,
             "aliases": r["aliases"]} for m in instruments.FILES for r in instruments.rows(m)]
    try:
        names = heatmap._binance_assets() or {}
    except Exception:  # noqa: BLE001
        names = {}
    for prefix, venue in VENUES.items():
        with contextlib.suppress(Exception):  # network: a venue that fails is left out, the others still search
            out += crypto_rows(prefix, market.ccxt_client(venue).markets.values(), names)
    return out


def crypto_rows(prefix: str, markets: Any, names: dict[str, Any]) -> list[dict[str, str]]:
    """A venue's active USDT spot pairs (BTCUSDT) and linear perpetuals (BTCUSDT.P), by the venue's own ids."""
    rows = []
    for m in markets:
        if m.get("quote") != "USDT" or m.get("active") is False:
            continue
        if m.get("spot"):
            ticker, kind = m["id"], ""
        elif m.get("swap") and m.get("linear"):
            ticker, kind = m["id"] + ".P", " perpetual"
        else:
            continue  # dated futures, options, inverse contracts
        coin = re.sub(r"^\d{3,}", "", m["base"]) or m["base"]  # 1000PEPE is PEPE in thousands
        name = (names.get(coin) or {}).get("name") or coin
        rows.append({"symbol": f"{prefix}:{ticker}", "ticker": ticker, "name": name + kind, "market": "crypto",
                     "base": coin})
    return sorted(rows, key=lambda r: r["ticker"])


def catalog() -> list[dict[str, str]]:
    global _catalog, _catalog_at
    complete = _catalog is not None and all(any(c["symbol"].startswith(p + ":") for c in _catalog) for p in VENUES)
    if _catalog is None or time.monotonic() - _catalog_at >= (CATALOG_TTL if complete else RETRY):
        _catalog, _catalog_at = _build(), time.monotonic()
    return _catalog


def _rank(c: dict[str, str], q: str) -> int | None:
    t, base, name = c["ticker"].upper(), c.get("base", "").upper(), c["name"].upper()
    if q in (a.upper() for a in c.get("aliases", ())):
        return -1  # "xau", "oil", "dxy": a curated alias beats any ticker match
    if q in (t, base):
        return 0
    if t.startswith(q):
        return 1
    if any(w.startswith(q) for w in name.split()):
        return 2
    if q in t:
        return 3
    if q in name:
        return 4
    return None


def search(q: str, watch: list[str], limit: int = 12, items: list[dict[str, str]] | None = None) -> list[dict[str, Any]]:
    """Best matches first: exact ticker (or coin, so "btc" finds BTCUSDT), ticker prefix, a name word, then contains.
    Ties: watchlist first, then shorter tickers."""
    prefix, _, q = q.strip().upper().rpartition(":")
    if not q:
        return []
    mkt = PREFIX_MARKET.get(prefix)  # "IDX:BB" searches IDX only; an unknown prefix searches everything
    venue = prefix + ":" if prefix in VENUES else ""  # "BYBIT:BTC" searches Bybit only
    perp = q.endswith(".P") and len(q) > 2  # "sol.p": SOL's perpetuals only
    if perp:
        q = q[:-2]
    watched = set(watch)
    scored = [(r, c) for c in (items if items is not None else catalog())
              if (mkt is None or c["market"] == mkt) and c["symbol"].startswith(venue)
              and (not perp or c["ticker"].endswith(".P")) and (r := _rank(c, q)) is not None]
    scored.sort(key=lambda rc: (rc[0], rc[1]["symbol"] not in watched, len(rc[1]["ticker"]), rc[1]["ticker"]))
    return [{k: c[k] for k in ("symbol", "ticker", "name", "market")} for _, c in scored[:limit]]
