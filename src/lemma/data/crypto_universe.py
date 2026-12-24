"""The crypto universe for batches: the most traded USDT pairs on Binance spot, free public REST, no key.

`top(n)` ranks Binance spot USDT pairs by 24h quote volume and keeps only coins that also trade as a Binance USDT-M
perpetual on a coin (`underlyingType` COIN): that drops tokenized stocks (NVDAB, MSTRB, ...), index and pre-market
contracts, and most stablecoins. Stablecoins and fiat (USDC, FDUSD, EUR, ...), leveraged tokens (BTCUP, ...) and
wrapped copies (WBTC, WBETH) are dropped by name as well. The list is saved to
`data/cache/crypto_universe.json` and reused for a week, so reruns of a batch test the same coins.

Limit (say it in every report): today's most traded coins, so coins that died or were delisted are missing from the
past (survivorship); a batch over this list leans optimistic for long strategies and pessimistic for shorts.
Bars come from Binance spot (`BINANCE:XXXUSDT`); perpetuals are tested on their spot pair (engine.perp_problem).
"""

from __future__ import annotations

import json
import logging
import os
import re
import threading
import time
import urllib.request
from pathlib import Path
from typing import Any

from lemma.data import binance_budget

log = logging.getLogger(__name__)
ROOT = Path(__file__).resolve().parents[3]
CACHE = ROOT / "data" / "cache" / "crypto_universe.json"
URL = "https://api.binance.com/api/v3/ticker/24hr"
PERPS = "https://fapi.binance.com/fapi/v1/exchangeInfo"
MAX_AGE = 7 * 86_400
# Tokenised US stocks and funds (NVDAB, SPCXB): spot pairs like any coin, 131 of them on 2026-12-25
SPOT_INFO = "https://data-api.binance.vision/api/v3/exchangeInfo?permissions=SPOT"
STOCK_FILE = ROOT / "data" / "cache" / "stock_tokens.json"
STOCK_SEED = ROOT / "config" / "round22" / "stock_tokens.json"
STOCK_GROUP = "TRD_GRP_261"  # the trading group Binance gives every stock token and no coin (checked 2026-12-25)
MIN_STOCKS = 50              # a shorter list is a broken answer
STOCK_AGE, STOCK_RETRY = 86_400, 3_600
NOT_COINS = {"USDC", "FDUSD", "TUSD", "BUSD", "DAI", "USDP", "USDD", "PYUSD", "USD1", "USDE", "EUR", "EURI", "AEUR",
             "TRY", "BRL", "GBP", "AUD", "UST", "PAXG", "XAUT", "WBTC", "WBETH", "BFUSD", "RLUSD", "XUSD"}
LEVERAGED = re.compile(r"(.{3,})(UP|DOWN|BULL|BEAR)$")


def leveraged(base: str, bases: set[str]) -> bool:
    """A leveraged token (BTCUP, ETHBULL): what stands before the suffix is itself a coin in the same list. The suffix
    alone also matched the coins JUP and SYRUP and dropped them from every list (found in round 8, fixed 2026-12-06)."""
    m = LEVERAGED.match(base)
    return bool(m and m.group(1) in bases)


def _read_stock_tokens() -> set[str]:
    """Binance's stock tokens by two of its own marks, so a new one is caught by either: the trading group of the spot pair, and the
    name of a stock perp plus "B" (NVDA, NVDAB). A base with a coin perp is a coin."""
    spot, perps = _get(SPOT_INFO)["symbols"], _get(PERPS)["symbols"]
    coins = {s["baseAsset"] for s in perps if s.get("underlyingType") == "COIN"}
    stocks = {s["baseAsset"] for s in perps if s.get("contractType") == "TRADIFI_PERPETUAL"}
    marked = {s["baseAsset"] for s in spot if any(STOCK_GROUP in g for g in s.get("permissionSets") or [])}
    if marked & coins:  # the group is no longer kept for stocks
        log.warning("%s now holds coins too: stock tokens are told by name only", STOCK_GROUP)
        marked = set()
    named = {b for s in spot if s["status"] == "TRADING" and (b := s["baseAsset"]).endswith("B") and b[:-1] in stocks}
    if len(found := (marked | named) - coins) < MIN_STOCKS:
        raise RuntimeError(f"Binance named only {len(found)} stock tokens")
    return found


_stocks: set[str] = set()
_stocks_until = 0.0
_stocks_lock = threading.Lock()


def stock_tokens() -> set[str]:
    """Every stock token seen so far, read again once a day. One that stops trading stays in: its old bars stay in the books' tables.
    When Binance cannot be read the last list is used: Coin Rotation needs 20 days of bars before it holds a new pair."""
    global _stocks, _stocks_until
    with _stocks_lock:
        if time.time() < _stocks_until:
            return _stocks
        _stocks |= set(json.loads(STOCK_SEED.read_text(encoding="utf-8"))["tokens"])
        try:
            saved = json.loads(STOCK_FILE.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            saved = {"saved_at": 0, "tokens": []}
        _stocks |= set(saved["tokens"])
        _stocks_until = saved["saved_at"] + STOCK_AGE
        if time.time() >= _stocks_until:
            try:
                _stocks |= _read_stock_tokens()
                STOCK_FILE.parent.mkdir(parents=True, exist_ok=True)
                tmp = STOCK_FILE.with_suffix(f".{os.getpid()}.tmp")
                tmp.write_text(json.dumps({"saved_at": time.time(), "tokens": sorted(_stocks)}), encoding="utf-8")
                os.replace(tmp, STOCK_FILE)
                _stocks_until = time.time() + STOCK_AGE
            except Exception as e:  # noqa: BLE001 - the last list stands, and it is asked again in an hour
                log.warning("stock tokens not read, the last list stands (%s: %s)", type(e).__name__, str(e)[:120])
                _stocks_until = time.time() + STOCK_RETRY
        return _stocks


def not_a_coin(base: str, bases: set[str]) -> bool:
    """A stablecoin, fiat, gold or wrapped token (NOT_COINS), a leveraged token, a ratio contract (ETHBTC: one coin
    priced in another, both in the same list) or a tokenised stock, so nothing a coin scan should trade."""
    ratio = len(base) >= 6 and any(base.endswith(q) and base[:-3] in bases for q in ("BTC", "ETH"))
    return base in NOT_COINS or leveraged(base, bases) or ratio or base in stock_tokens()


def _get(url: str) -> Any:
    req = urllib.request.Request(url, headers={"User-Agent": "lemma/0.1"})
    with binance_budget.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode("utf-8"))


def perp_bases(info: dict[str, Any]) -> set[str]:
    """Coins with a live Binance USDT-M perpetual, as their spot base (1000PEPE -> PEPE)."""
    return {re.sub(r"^(1000000|1000|1M)", "", str(x.get("baseAsset", ""))) for x in info.get("symbols", [])
            if x.get("quoteAsset") == "USDT" and x.get("contractType") == "PERPETUAL" and x.get("status") == "TRADING"
            and x.get("underlyingType") == "COIN"}


def _rank(tickers: list[dict[str, Any]], n: int, perps: set[str] | None = None) -> list[dict[str, Any]]:
    rows, bases = [], {str(t.get("symbol", ""))[:-4] for t in tickers if str(t.get("symbol", "")).endswith("USDT")}
    for t in tickers:
        sym = str(t.get("symbol", ""))
        if not sym.endswith("USDT"):
            continue
        base = sym[:-4]
        if not base or not_a_coin(base, bases) or not re.fullmatch(r"[A-Z0-9]{1,15}", base):
            continue
        if perps is not None and base not in perps:
            continue
        try:
            qv, trades = float(t.get("quoteVolume") or 0), int(t.get("count") or 0)
        except (TypeError, ValueError):
            continue
        if qv > 0 and trades > 0:  # a pair with no trades today is halted or delisted
            rows.append({"symbol": f"BINANCE:{sym}", "base": base, "quote_volume_24h": qv})
    return sorted(rows, key=lambda r: -r["quote_volume_24h"])[:n]


def top(n: int = 40, refresh: bool = False) -> list[dict[str, Any]]:
    """The `n` most traded Binance spot USDT coins: [{symbol, base, quote_volume_24h}], best first."""
    try:
        saved = json.loads(CACHE.read_text(encoding="utf-8"))
        if not refresh and time.time() - saved["saved_at"] < MAX_AGE and len(saved["rows"]) >= n:
            return saved["rows"][:n]
    except (OSError, ValueError, KeyError):
        pass
    rows = _rank(_get(URL), max(n, 100), perp_bases(_get(PERPS)))
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    CACHE.write_text(json.dumps({"saved_at": time.time(), "source": URL, "rows": rows}), encoding="utf-8")
    return rows[:n]


# ── every perpetual on a venue (the Tester's "All Binance" / "All Bybit" batches, 2026-11-28) ──
PERP_TICKERS = {"binance": "https://fapi.binance.com/fapi/v1/ticker/24hr",
                "bybit": "https://api.bybit.com/v5/market/tickers?category=linear"}
BYBIT_INSTRUMENTS = "https://api.bybit.com/v5/market/instruments-info?category=linear&limit=1000"


def _base(sym: str) -> str:
    return re.sub(r"^(1000000|10000|1000|1M)", "", sym[:-4])  # 1000PEPEUSDT -> PEPE


def _perp_rows(venue: str) -> list[dict[str, Any]]:
    """Live USDT-margined coin perpetuals on `venue`, most traded first: [{symbol, base, quote_volume_24h}]."""
    if venue == "binance":
        info = _get(PERPS)
        live = {str(x["symbol"]) for x in info.get("symbols", []) if x.get("quoteAsset") == "USDT"
                and x.get("contractType") == "PERPETUAL" and x.get("status") == "TRADING"
                and x.get("underlyingType") == "COIN"}  # COIN drops tokenized stocks, indexes and pre-market contracts
        vol = {str(t.get("symbol")): float(t.get("quoteVolume") or 0) for t in _get(PERP_TICKERS["binance"])}
    elif venue == "bybit":
        live, cursor = set(), ""
        while True:  # paged
            page = _get(BYBIT_INSTRUMENTS + (f"&cursor={cursor}" if cursor else ""))["result"]
            # coins only: Bybit also lists US stocks, ETFs, commodities and FX as perps (symbolType stock / ETF /
            # commodity / forex, 2026-11-28: 325 of 839); "" and "innovation" are coins
            live |= {str(i["symbol"]) for i in page["list"] if i.get("status") == "Trading"
                     and i.get("quoteCoin") == "USDT" and i.get("contractType") == "LinearPerpetual"
                     and i.get("symbolType", "") in ("", "innovation") and not i.get("marketRegion")}
            cursor = page.get("nextPageCursor") or ""
            if not cursor or not page["list"]:
                break
        vol = {str(t.get("symbol")): float(t.get("turnover24h") or 0)
               for t in _get(PERP_TICKERS["bybit"])["result"]["list"]}
    else:
        raise ValueError(f"Unknown venue {venue!r}: use binance or bybit.")
    rows, bases = [], {_base(s) for s in live}
    for sym in live:
        base = _base(sym)
        # {1,20}: one-letter coins are real (W, S, A, ...: 13 live Binance perps on 2026-12-06)
        if not sym.endswith("USDT") or not_a_coin(base, bases) \
                or not re.fullmatch(r"[A-Z0-9]{1,20}", sym[:-4]) or vol.get(sym, 0) <= 0:
            continue  # stablecoins, gold tokens, odd ids, and contracts with no trading today
        rows.append({"symbol": f"{venue.upper()}:{sym}.P", "base": base, "quote_volume_24h": vol[sym]})
    return sorted(rows, key=lambda r: -r["quote_volume_24h"])


def perps(venue: str, refresh: bool = False) -> list[dict[str, Any]]:
    """Every live USDT perpetual on Binance or Bybit, saved for a week so reruns of a batch test the same coins.
    Same survivorship limit as `top`: only coins trading today."""
    path = CACHE.with_name(f"crypto_perps_{venue}.json")
    try:
        saved = json.loads(path.read_text(encoding="utf-8"))
        if not refresh and time.time() - saved["saved_at"] < MAX_AGE and saved["rows"]:
            return saved["rows"]
    except (OSError, ValueError, KeyError):
        pass
    rows = _perp_rows(venue)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"saved_at": time.time(), "source": PERP_TICKERS.get(venue), "rows": rows}), encoding="utf-8")
    return rows
