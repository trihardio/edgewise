"""The Chart screen's symbol details panel (TradingView's "Symbol details"): name, listing, key statistics, EPS
history and profile links for one symbol. Free sources only, nothing invented: a figure no source gives is None and
the UI prints "—".

  stock (IDX, US)  Yahoo Finance via yfinance: Ticker.info (name, sector, market cap, P/E, EPS, dividend yield, ...)
                   and the earnings calendar (reported vs estimated EPS). Cached 1 hour per ticker.
  crypto           CoinGecko's public API without a key: one `coins/markets` list (circulating supply, market cap,
                   fully diluted value, logo; cached 1 hour) and `coins/{id}` for the profile links (cached 24 hours;
                   the free tier allows roughly 10-30 calls a minute, so a failure is remembered for 5 minutes).
                   Trading volume 24h, open interest and the funding rate come from the exchange itself through ccxt
                   (cached 60 s). 24h liquidations have no free public feed (Binance and Bybit only stream them), so
                   that row is not returned.
  forex, commodity name and kind from config/universe; no statistics.

The CoinGecko coin is matched by ticker and then checked against the exchange price (within 5%, 1000x contracts
scaled), because tickers are reused: a mismatch drops the CoinGecko figures instead of showing another coin's.
"""

from __future__ import annotations

import json
import math
import threading
import time
import urllib.request
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, date, datetime, timedelta
from typing import Any

from lemma.data import do_not_hold, instruments
from lemma.data.market import CEX, DataError, ccxt_client, ccxt_symbol

CG = "https://api.coingecko.com/api/v3"
CG_PAGES = 2  # the 500 largest coins by market cap
STOCK_TTL, CG_LIST_TTL, CG_LINKS_TTL, VENUE_TTL, CG_RETRY = 3600, 3600, 86_400, 60, 300
QUOTE_NAMES = {"USDT": "TetherUS", "USDC": "USD Coin", "BUSD": "Binance USD", "FDUSD": "First Digital USD",
               "USD": "US Dollar", "BTC": "Bitcoin", "ETH": "Ethereum"}
EXCHANGE_NAMES = {"IDX": "IDX", "BINANCE": "Binance", "BYBIT": "Bybit", "OKX": "OKX", "COINBASE": "Coinbase",
                  "KRAKEN": "Kraken", "FX": "Forex", "TVC": "TradingView index", "COMEX": "COMEX", "NYMEX": "NYMEX",
                  "CBOT": "CBOT", "ICEUS": "ICE US", "CME": "CME"}

_cache: dict[Any, tuple[float, Any]] = {}
_lock = threading.Lock()


def _ttl(key: Any, ttl: float, fn: Callable[[], Any], retry: float | None = None) -> Any:
    """Tiny TTL cache. Errors are not cached. A None result is kept for `retry` seconds (default `ttl`), so a
    rate-limited API is asked again after 5 minutes, not on every request."""
    with _lock:
        hit = _cache.get(key)
        if hit and time.monotonic() < hit[0]:
            return hit[1]
    value = fn()
    with _lock:
        _cache[key] = (time.monotonic() + (retry if value is None and retry is not None else ttl), value)
    return value


def clear_cache() -> None:
    with _lock:
        _cache.clear()


def _num(v: Any) -> float | None:
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return None if math.isnan(f) or math.isinf(f) else f


def _get_json(url: str) -> Any:
    req = urllib.request.Request(url, headers={"User-Agent": "terminal-symbol-details/1.0", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.loads(r.read().decode("utf-8"))


# ── stocks ───────────────────────────────────────────────────
def _yf_ticker(symbol: str) -> str:
    prefix, _, ticker = symbol.partition(":")
    if prefix.upper() == "IDX":
        return instruments.yahoo_symbol(symbol)  # BBRI -> BBRI.JK, COMPOSITE -> ^JKSE
    return ticker.replace(".", "-")


def _eps_rows(tk: Any) -> list[dict[str, Any]]:
    """Reported vs estimated EPS, oldest first, the last 8 reported quarters plus the next estimate. Yahoo's earnings
    calendar carries both; for many IDX names it carries neither, so the list is then empty."""
    rows: list[dict[str, Any]] = []
    try:
        df = tk.get_earnings_dates(limit=12)
    except Exception:  # noqa: BLE001 - optional section
        df = None
    if df is not None and not df.empty:
        for ts, r in df.iterrows():
            actual, est = _num(r.get("Reported EPS")), _num(r.get("EPS Estimate"))
            if actual is not None or est is not None:
                rows.append({"period": str(ts.date()), "actual": actual, "estimate": est})
    if not any(r["actual"] is not None for r in rows):
        try:
            hist = tk.get_earnings_history()
        except Exception:  # noqa: BLE001
            hist = None
        if hist is not None and not hist.empty:
            rows = [{"period": str(i)[:10], "actual": _num(r.get("epsActual")), "estimate": _num(r.get("epsEstimate"))}
                    for i, r in hist.iterrows() if _num(r.get("epsActual")) is not None]
    cutoff = (date.today() - timedelta(days=3 * 365)).isoformat()  # Yahoo keeps stale rows (BUMI: 2010-2016): only recent quarters
    rows = sorted((r for r in rows if r["period"] >= cutoff), key=lambda r: r["period"])
    reported = [r for r in rows if r["actual"] is not None][-8:]
    upcoming = [r for r in rows if r["actual"] is None and r["period"] > (reported[-1]["period"] if reported else "")][:1]
    return reported + upcoming


def _stock(symbol: str) -> dict[str, Any]:
    prefix = symbol.partition(":")[0].upper()
    t = _yf_ticker(symbol)

    def fetch() -> dict[str, Any]:
        import yfinance as yf

        tk = yf.Ticker(t)
        with ThreadPoolExecutor(2) as pool:
            fi, fe = pool.submit(lambda: tk.info or {}), pool.submit(_eps_rows, tk)
            info = fi.result()
            eps = fe.result()
        if not (info.get("longName") or info.get("shortName")):
            raise DataError(f"Yahoo Finance has no company data for {t}")
        dy = _num(info.get("dividendYield"))  # Yahoo now gives this in percent (0.3 = 0.3%)
        if dy is None and _num(info.get("trailingAnnualDividendYield")) is not None:
            dy = _num(info.get("trailingAnnualDividendYield")) * 100  # type: ignore[operator]
        margin = _num(info.get("profitMargins"))
        site = info.get("website")
        return {
            "name": info.get("longName") or info.get("shortName"),
            "exchange": "IDX" if prefix == "IDX" else info.get("fullExchangeName") or EXCHANGE_NAMES.get(prefix, prefix),
            "type_label": {"EQUITY": "Stock", "INDEX": "Index", "ETF": "ETF"}.get(info.get("quoteType"), "Stock"),
            "etf": info.get("quoteType") == "ETF",
            "sector": info.get("sector"), "industry": info.get("industry"), "currency": info.get("currency"),
            "stats": {"market_cap": _num(info.get("marketCap")), "dividend_yield_pct": dy,
                      "pe_ttm": _num(info.get("trailingPE")), "eps_ttm": _num(info.get("trailingEps")),
                      "revenue_ttm": _num(info.get("totalRevenue")),
                      "net_margin_pct": None if margin is None else margin * 100,
                      "shares_outstanding": _num(info.get("sharesOutstanding")),
                      "high_52w": _num(info.get("fiftyTwoWeekHigh")), "low_52w": _num(info.get("fiftyTwoWeekLow")),
                      "beta": _num(info.get("beta"))},
            "eps": eps,
            "links": _stock_links(prefix, symbol.partition(":")[2], site),
            "sources": ["Yahoo Finance via yfinance"],
        }

    return _ttl(("stock", t), STOCK_TTL, fetch)


def _floor(symbol: str) -> dict[str, Any] | None:
    """The price floors of a US stock (brief/floors.py) from finished daily bars; None when the bars did not load."""
    from lemma.brief import floors
    from lemma.data.market import load_ohlcv
    from lemma.screener.hunt import closed_only

    def fetch() -> dict[str, Any]:
        start = (datetime.now(UTC) - timedelta(days=5 * 365)).strftime("%Y-%m-%d")  # the slowest swing halves in 500 sessions
        return floors.of_us(symbol.partition(":")[2], closed_only(load_ohlcv(symbol, "1d", start=start), "1d", "us", time.time())["close"])

    try:
        return _ttl(("floor", symbol), STOCK_TTL, fetch)
    except Exception:  # noqa: BLE001 - one block; the panel stands without it
        return None


def _stock_links(prefix: str, ticker: str, site: str | None) -> list[dict[str, str]]:
    out = [{"label": "Company website", "url": site}] if site and site.startswith("http") else []
    if prefix == "IDX":  # idx.co.id answers scripts with 403 but opens in a browser; the list page, not a guessed deep link
        out.append({"label": "IDX company profiles and filings", "url": "https://www.idx.co.id/en/listed-companies/company-profiles/"})
    elif ticker:
        out.append({"label": "SEC EDGAR filings",
                    "url": f"https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK={ticker}&type=&dateb=&owner=include&count=40"})
    return out


# ── crypto ───────────────────────────────────────────────────
def _split(raw: str) -> tuple[str, str, int]:
    """BTCUSDT -> (BTC, USDT, 1); 1000PEPEUSDT -> (PEPE, USDT, 1000)."""
    import re

    for q in ("USDT", "USDC", "FDUSD", "BUSD", "USD", "BTC", "ETH"):
        if raw.upper().endswith(q) and len(raw) > len(q):
            base, quote = raw[: -len(q)].upper(), q
            break
    else:
        return raw.upper(), "", 1
    m = re.match(r"^(1000+)(?=[A-Z])", base)
    return (base[m.end():], quote, int(m.group(1))) if m else (base, quote, 1)


def _cg_list() -> list[dict[str, Any]] | None:
    """The largest coins by market cap, cached an hour; None (retried after 5 minutes) when CoinGecko refuses."""
    def fetch() -> list[dict[str, Any]] | None:
        try:
            rows: list[dict[str, Any]] = []
            for page in range(1, CG_PAGES + 1):
                rows += _get_json(f"{CG}/coins/markets?vs_currency=usd&order=market_cap_desc&per_page=250&page={page}")
            return rows
        except Exception:  # noqa: BLE001 - rate limit or offline: the panel shows "—", the exchange figures still come
            return None

    return _ttl(("cg-list",), CG_LIST_TTL, fetch, CG_RETRY)


def _cg_links(coin_id: str) -> list[dict[str, str]]:
    def fetch() -> list[dict[str, str]] | None:
        try:
            d = _get_json(f"{CG}/coins/{coin_id}?localization=false&tickers=false&market_data=false"
                          "&community_data=false&developer_data=false&sparkline=false")
        except Exception:  # noqa: BLE001
            return None
        k = d.get("links") or {}
        first = lambda v: next((x for x in (v if isinstance(v, list) else [v]) if x), None)
        repos = (k.get("repos_url") or {}).get("github")
        social = [("Twitter / X", f"https://x.com/{k['twitter_screen_name']}" if k.get("twitter_screen_name") else None),
                  ("Reddit", k.get("subreddit_url")),
                  ("Telegram", f"https://t.me/{k['telegram_channel_identifier']}" if k.get("telegram_channel_identifier") else None),
                  ("Forum", first(k.get("official_forum_url")))]
        pairs = [("Website", first(k.get("homepage"))), ("Source code", first(repos)),
                 ("Explorer", first(k.get("blockchain_site"))), ("Whitepaper", first(k.get("whitepaper")))] + social
        return [{"label": a, "url": u} for a, u in pairs if u and str(u).startswith("http")]

    return _ttl(("cg-links", coin_id), CG_LINKS_TTL, fetch, CG_RETRY) or []


def _venue(prefix: str, ticker: str) -> dict[str, Any]:
    """24h volume (USDT) of the symbol itself, and the perpetual's open interest and funding rate."""
    venue = CEX[prefix]

    def fetch() -> dict[str, Any]:
        ex = ccxt_client(venue)
        raw = ticker[:-2] if ticker.upper().endswith(".P") else ticker
        out: dict[str, Any] = {"last": None, "volume_24h": None, "open_interest": None, "funding_rate_pct": None}
        try:
            tk = ex.fetch_ticker(ccxt_symbol(ex, ticker))
            out["last"], out["volume_24h"] = _num(tk.get("last")), _num(tk.get("quoteVolume"))
        except Exception:  # noqa: BLE001, S110 - each figure on its own: a missing one is "—"
            pass
        try:
            perp = ccxt_symbol(ex, raw + ".P")
            fr = _num(ex.fetch_funding_rate(perp).get("fundingRate"))
            out["funding_rate_pct"] = None if fr is None else fr * 100
            oi = ex.fetch_open_interest(perp)
            amount, value = _num(oi.get("openInterestAmount")), _num(oi.get("openInterestValue"))
            if value is None and amount is not None:
                px = out["last"] if ticker.upper().endswith(".P") else _num(ex.fetch_ticker(perp).get("last"))
                value = None if px is None else amount * px  # contracts x perpetual price = USDT notional
            out["open_interest"] = value
        except Exception:  # noqa: BLE001, S110 - no perpetual for this coin
            pass
        return out

    return _ttl(("venue", prefix, ticker), VENUE_TTL, fetch)


def _crypto(symbol: str) -> dict[str, Any]:
    prefix, _, ticker = symbol.partition(":")
    prefix = prefix.upper()
    perp = ticker.upper().endswith(".P")
    base, quote, mult = _split(ticker[:-2] if perp else ticker)
    venue = _venue(prefix, ticker)
    coin = None
    notes: list[str] = []
    rows = _cg_list()
    if rows is None:
        notes.append("CoinGecko did not answer (rate limit or offline): supply, market cap and links are blank.")
    else:
        cand = next((r for r in rows if str(r.get("symbol", "")).upper() == base), None)
        px = venue["last"]
        cg_px = _num(cand.get("current_price")) if cand else None
        if cand and px and cg_px and abs(cg_px * mult / px - 1) < 0.05:
            coin = cand
        elif cand:  # same ticker, other coin (or a stale price): never show it as this one
            notes.append(f"CoinGecko's {base} does not match the {prefix.title()} price, so its figures are left out.")
    cap, circ = (_num(coin.get("market_cap")), _num(coin.get("circulating_supply"))) if coin else (None, None)
    vol = venue["volume_24h"]
    stats = {"volume_24h": vol, "market_cap": cap, "fdv": _num(coin.get("fully_diluted_valuation")) if coin else None,
             "vol_mcap": vol / cap if vol is not None and cap else None, "circulating_supply": circ,
             "open_interest": venue["open_interest"], "funding_rate_pct": venue["funding_rate_pct"]}
    name = (coin or {}).get("name")
    if not name:
        try:
            from lemma.data import heatmap

            name = ((heatmap._binance_assets() or {}).get(base) or {}).get("name")
        except Exception:  # noqa: BLE001
            name = None
    name = name or base
    return {
        "name": f"{name} / {QUOTE_NAMES.get(quote, quote)}" + (" Perpetual" if perp else ""),
        "exchange": EXCHANGE_NAMES.get(prefix, prefix.title()), "type_label": "Perpetual • Crypto" if perp else "Spot • Crypto",
        "sector": None, "industry": None, "currency": quote or "USD", "logo": (coin or {}).get("image"),
        "base": base, "stats": stats, "eps": [], "links": _cg_links(coin["id"]) if coin else [], "notes": notes,
        "sources": [s for s, ok in ((f"{prefix.title()} via ccxt", True), ("CoinGecko public API", coin is not None)) if ok],
    }


# ── everything else ──────────────────────────────────────────
def _macro(symbol: str) -> dict[str, Any]:
    prefix = symbol.partition(":")[0].upper()
    row = instruments.row(symbol) or {}
    return {"name": row.get("name") or symbol.partition(":")[2], "exchange": EXCHANGE_NAMES.get(prefix, prefix),
            "type_label": "Futures • Commodity" if instruments.MARKET_OF_PREFIX.get(prefix) == "commodity" else "Forex",
            "sector": None, "industry": None, "currency": None, "stats": {}, "eps": [], "links": [],
            "sources": ["config/universe"]}


def build(symbol: str) -> dict[str, Any]:
    """The panel's data for one TradingView-style symbol. Raises DataError for a symbol with no source here."""
    prefix = symbol.partition(":")[0].upper()
    if prefix in CEX:
        kind, body = "crypto", _crypto(symbol)
    elif prefix == "IDX" or prefix in {"US", "NASDAQ", "NYSE", "AMEX", "ARCA", "BATS"}:
        kind, body = "stock", _stock(symbol)
        if prefix == "IDX":
            body = {**body, "avoid": do_not_hold.lookup(symbol)}
        elif not body["etf"]:
            body = {**body, "avoid": do_not_hold.lookup(symbol), "floor": _floor(symbol)}
    elif prefix in instruments.MARKET_OF_PREFIX:
        kind, body = "macro", _macro(symbol)
    else:
        raise DataError(f"No symbol details for {symbol[:40]}.")
    return {"symbol": symbol, "kind": kind, "ticker": symbol.partition(":")[2], "logo": None, "notes": [], **body}
