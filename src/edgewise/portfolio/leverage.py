"""Leverage for paper trades (Decision Log D-108): the most a position may use, the margin it ties up, and the price
where an exchange would liquidate it. Paper only: nothing here places or changes anything at an exchange.

- Crypto, forex and commodities trade on margin; IDX and US stay cash accounts (no leverage).
- Crypto, and gold and silver (Binance's XAUUSDT and XAGUSDT perps), use Binance USD-M futures' own brackets: the max
  leverage and maintenance margin for each position size, from GET /fapi/v1/leverageBracket. That endpoint needs an
  API key, read from BINANCE_API_KEY and BINANCE_API_SECRET in the environment or .env. Make the key read-only
  ("Enable Reading" only). The table is cached for a day.
- Everything else (no key, a coin Binance futures does not list, FX pairs, oil, gas, grains) uses
  config/risk.yaml → position.max_leverage_<market>, with the maintenance margin at half the initial margin (a common
  broker stop-out level).
- Liquidation follows Binance's isolated-margin formula for one position (fees left out):
  LP = (margin + cum − side·qty·entry) / (qty·mmr − side·qty), side = +1 long, −1 short.

Risk per trade does not change with leverage: the size comes from the stop (portfolio.risk.plan). Leverage only sets
how much margin the position ties up, and so where liquidation sits.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

from edgewise.data import binance_budget
from edgewise.portfolio import risk as riskmod

ROOT = Path(__file__).resolve().parents[3]
URL = "https://fapi.binance.com/fapi/v1/leverageBracket"
MARGIN_MARKETS = ("crypto", "forex", "commodity")
METALS = {"GC": "XAUUSDT", "SI": "XAGUSDT"}  # COMEX gold and silver → Binance's perps on the same metal
TTL, RETRY = 86_400, 600  # the table once a day; after a failed read, try again in 10 minutes
_cache: dict[str, Any] = {"table": None, "at": 0.0, "tried": 0.0, "error": None}


def _key() -> tuple[str, str] | None:
    """BINANCE_API_KEY and BINANCE_API_SECRET from the environment, else from .env (never logged)."""
    env = {k: os.environ.get(k, "") for k in ("BINANCE_API_KEY", "BINANCE_API_SECRET")}
    dot = ROOT / ".env"
    if not all(env.values()) and dot.exists():
        for line in dot.read_text().splitlines():
            k, _, v = line.partition("=")
            if k.strip() in env and not env[k.strip()]:
                env[k.strip()] = v.strip().strip("'\"")
    return (env["BINANCE_API_KEY"], env["BINANCE_API_SECRET"]) if all(env.values()) else None


def _fetch(key: str, secret: str) -> dict[str, list[dict[str, float]]]:
    q = urllib.parse.urlencode({"timestamp": int(time.time() * 1000), "recvWindow": 10_000})
    sig = hmac.new(secret.encode(), q.encode(), hashlib.sha256).hexdigest()
    req = urllib.request.Request(f"{URL}?{q}&signature={sig}", headers={"X-MBX-APIKEY": key})
    with binance_budget.urlopen(req, timeout=15) as r:
        rows = json.loads(r.read())
    return {row["symbol"]: sorted(({k: float(b[k]) for k in ("initialLeverage", "notionalFloor", "notionalCap",
                                                               "maintMarginRatio", "cum")} for b in row["brackets"]),
                                  key=lambda b: b["notionalFloor"]) for row in rows}


def brackets() -> dict[str, list[dict[str, float]]] | None:
    """Binance's brackets by symbol (cached a day), or None with no key or before the first good read."""
    now = time.time()
    if _cache["table"] is not None and now - _cache["at"] < TTL:
        return _cache["table"]
    key = _key()
    if key is None or now - _cache["tried"] < RETRY:
        return _cache["table"]
    _cache["tried"] = now
    try:
        _cache.update(table=_fetch(*key), at=now, error=None)
    except Exception as e:  # noqa: BLE001 — a bad key or no network: keep the last table (or the fallback), say why
        _cache["error"] = str(e)[:200]
    return _cache["table"]


def binance_symbol(symbol: str, market: str) -> str | None:
    """The Binance USD-M perp that sets this symbol's leverage: the same USDT coin on any venue, or gold and silver."""
    ticker = symbol.split(":")[-1].upper().removesuffix(".P")
    if market == "crypto":
        return ticker if ticker.endswith("USDT") and ticker.isalnum() else None
    if market == "commodity":
        return METALS.get(ticker.rstrip("!0123456789"))
    return None


def tier(symbol: str, market: str, notional: float, limits: dict[str, Any]) -> dict[str, Any]:
    """Max leverage, maintenance margin rate and amount for a position of this notional, and where they came from."""
    if market not in MARGIN_MARKETS:
        return {"max": 1.0, "mmr": 0.0, "cum": 0.0, "source": "cash account"}
    table, bsym = brackets(), binance_symbol(symbol, market)
    rows = (table or {}).get(bsym or "")
    if rows:
        b = next((b for b in rows if b["notionalFloor"] <= notional < b["notionalCap"]), rows[-1])
        return {"max": b["initialLeverage"], "mmr": b["maintMarginRatio"], "cum": b["cum"], "source": "Binance"}
    cap = float(limits["position"].get(f"max_leverage_{market}", 1))
    return {"max": cap, "mmr": None, "cum": 0.0, "source": "risk.yaml"}  # mmr None: half the initial margin


def liquidation(side: str, entry: float, qty: float, lev: float, mmr: float | None, cum: float = 0.0) -> float | None:
    """Binance's isolated-margin liquidation price for one position; None when it can't be reached (1×, or no size)."""
    if qty <= 0 or lev <= 1:
        return None
    s = 1 if side == "long" else -1
    rate = 0.5 / lev if mmr is None else mmr
    lp = (qty * entry / lev + cum - s * qty * entry) / (qty * rate - s * qty)
    return lp if lp > 0 else None


def stop_before_liquidation(side: str, stop: float, liq: float | None) -> bool:
    return liq is None or (stop > liq if side == "long" else stop < liq)


def highest(symbol: str, market: str, side: str, entry: float, stop: float, targets: list[float], equity: float,
            limits: dict[str, Any], risk_pct: float | None = None) -> float:
    """The paper ticket's "Auto": the highest whole leverage, up to the max for the position's size, at which the stop
    still triggers before liquidation; 1 when none does. Higher leverage only lowers the margin, so the size and bucket
    caps pass at least as easily as at any lower leverage."""
    for lev in range(int(tier(symbol, market, 0.0, limits)["max"]), 1, -1):
        s = riskmod.plan(symbol, side, entry, stop, targets, equity, lev, risk_pct)
        t = tier(symbol, market, s["position_value"], limits)
        if lev <= t["max"] and stop_before_liquidation(side, stop, liquidation(side, entry, s["qty"], lev, t["mmr"], t["cum"])):
            return float(lev)
    return 1.0
