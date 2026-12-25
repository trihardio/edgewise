"""Crypto screener table (Screener → Crypto): every USDT perpetual on Binance USDT-M futures or Bybit linear, in the
shape of Orion Terminal's table. Free public REST only, no keys.

Per venue, each rebuild makes a few all-symbol calls (24h tickers, funding) plus one 5-minute candle call per symbol.
Candles are kept in memory and only the missing ones are fetched, so a refresh asks for 1–3 candles per symbol.
Open-interest history is 5-minute data, so it is fetched at most every 5 minutes. Budget at ~550 perps:
Binance ~600 weight/min after the first load (~1,150) against 2,400, plus ~550 OI requests per 5 min against 1,000;
Bybit ~1,100 requests per rebuild against 600 per 5 s. Nothing runs while nobody has the screen open (screener.Lazy).

Definitions (also in docs/api.md): chg_5m / chg_1h = last price against the close 1 / 12 five-minute candles back;
vol_1h = quote volume of the last 12 candles; rvol_1h = vol_1h against the 24h hourly average; trd_15m = trades in
the last 3 candles (Binance only: Bybit candles carry no trade count); vlt_1h = high-low range of the last 12 candles
as % of the low; oi_chg_1h = change in open interest (contracts) over 12 five-minute points; funding_h = the
current funding rate divided by its interval in hours, in %; yz_vol = Yang-Zhang volatility of the last 288 five-minute
candles (24 h, the forming one included), annualised % with 365 days a year; null until 289 candles are held.
"""

from __future__ import annotations

import contextlib
import json
import math
import re
import threading
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from typing import Any

import pandas as pd
import yaml

from lemma.backtest.metrics import BARS_PER_YEAR
from lemma.data import binance_budget
from lemma.data import crypto_universe as cu
from lemma.data.heatmap import ROOT
from lemma.screener import Lazy, ScreenerError
from lemma.ta.volatility import yang_zhang

VENUES = ("binance", "bybit")
ALL = "all"  # both venues in one list, one row per coin
# Bybit's name -> Binance's for the same coin. Measured 2026-11-29: prices within 0.3%, and 24 h of price moves
# correlate 0.90 or more (PLAYSOUT: 498 hourly returns, 0.99). same_coin still checks the price each time.
ALIASES = {"BEAM": "BEAMX", "BROCCOLI": "BROCCOLI714", "DATA": "DATAIP", "SOLAYER": "LAYER", "NEIROCTO": "NEIRO",
           "OROCHI": "ON", "PUMPFUN": "PUMP", "RAYDIUM": "RAYSOL", "SKYAI1": "SKYAI", "PLAYSOUT": "PLAY",
           "NIULAI": "牛来", "LONGXIA": "龙虾"}
SAME_PRICE = 1.25  # the two tables can be minutes apart (hours after a restart), so a coin's two prices can differ
BARS = 289  # 24 h of 5-minute candles plus the one forming
STEP_MS = 300_000
OI_EVERY = 300.0
DAY = 86_400.0
BOOKS_TRADE = (0, 4 * 3600)  # seconds after 00:00 UTC: for 15 minutes from here Binance's open-interest limit belongs to the coin accounts
WORKERS = 20  # threads, not a rate: Bybit's rate is capped by bybit_wait
BYBIT_RATE = 25.0  # requests a second per process: Bybit's candles refill at ~30 a second after a short burst
# (measured 2026-11-29: at 50 a second, 176 of 514 coins got retCode 10006), well inside its documented 600 per 5 s
SPARK = 48


_bybit_lock = threading.Lock()
_bybit_next = 0.0  # monotonic time of the next free request slot


def bybit_wait() -> None:
    """Wait for this process's next Bybit request slot. Unpaced, a table build sent 1,030 requests in 3.5 s (2026-11-29):
    68 of 514 coins got candles, and the scan after it lost coins to HTTP 403."""
    global _bybit_next
    with _bybit_lock:
        at = max(time.monotonic(), _bybit_next)
        _bybit_next = at + 1 / BYBIT_RATE
    time.sleep(max(0.0, at - time.monotonic()))


def _get(url: str, **params: Any) -> Any:
    if url.startswith(Bybit.base):
        bybit_wait()
    if params:
        url += "?" + urllib.parse.urlencode(params)
    with binance_budget.urlopen(urllib.request.Request(url, headers={"User-Agent": "Lemma"}), timeout=15) as r:
        return json.load(r)


def _num(v: Any) -> float | None:
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return f if math.isfinite(f) else None


# ── venue adapters: each returns plain Python lists so the maths below is venue-neutral ──
class Binance:
    base = "https://fapi.binance.com"
    source = "Binance USDT-M futures public API"

    def perps(self) -> list[str]:
        info = _get(f"{self.base}/fapi/v1/exchangeInfo")
        return [s["symbol"] for s in info["symbols"] if s.get("contractType") == "PERPETUAL"
                and s.get("quoteAsset") == "USDT" and s.get("status") == "TRADING"
                and s.get("underlyingType", "COIN") == "COIN"]  # coins only: no index, pre-market or TradFi contracts

    def tickers(self) -> dict[str, dict[str, float | None]]:
        """last, chg_1d (%), vol_1d (quote), funding_h (%), oi (None: Binance has no all-symbol OI)."""
        t24 = {t["symbol"]: t for t in _get(f"{self.base}/fapi/v1/ticker/24hr")}
        prem = {p["symbol"]: p for p in _get(f"{self.base}/fapi/v1/premiumIndex")}
        hours = {f["symbol"]: f.get("fundingIntervalHours") or 8 for f in _get(f"{self.base}/fapi/v1/fundingInfo")}
        out = {}
        for s, t in t24.items():
            rate = _num(prem.get(s, {}).get("lastFundingRate"))
            out[s] = {"last": _num(t.get("lastPrice")), "chg_1d": _num(t.get("priceChangePercent")),
                      "vol_1d": _num(t.get("quoteVolume")), "oi": None,
                      "funding_h": None if rate is None else 100 * rate / hours.get(s, 8)}
        return out

    def candles(self, sym: str, n: int) -> list[list[float | None]]:
        """[open_ms, open, high, low, close, quote_volume, trades], oldest first."""
        rows = _get(f"{self.base}/fapi/v1/klines", symbol=sym, interval="5m", limit=n)
        return [[float(r[0]), float(r[1]), float(r[2]), float(r[3]), float(r[4]), float(r[7]), float(r[8])] for r in rows]

    def open_interest(self, sym: str) -> tuple[float | None, float | None]:
        """(OI value in USD now, % change in OI contracts over 1 h), from 13 five-minute points."""
        rows = _get(f"{self.base}/futures/data/openInterestHist", symbol=sym, period="5m", limit=13)
        if not rows:
            return None, None
        return _num(rows[-1]["sumOpenInterestValue"]), _pct(_num(rows[-1]["sumOpenInterest"]), _num(rows[0]["sumOpenInterest"]))


class Bybit:
    base = "https://api.bybit.com"
    source = "Bybit v5 public API (linear)"

    def perps(self) -> list[str]:
        out, cursor = [], ""
        while True:
            page = _get(f"{self.base}/v5/market/instruments-info", category="linear", limit=1000, cursor=cursor)["result"]
            out += [i["symbol"] for i in page["list"] if i.get("status") == "Trading" and i.get("quoteCoin") == "USDT"
                    and i.get("contractType") == "LinearPerpetual"
                    # coins only: Bybit lists US stocks, ETFs, commodities and FX as perps too (325 of 839 on 2026-11-28)
                    and i.get("symbolType", "") in ("", "innovation") and not i.get("marketRegion")]
            cursor = page.get("nextPageCursor") or ""
            if not cursor or not page["list"]:
                return out

    def tickers(self) -> dict[str, dict[str, float | None]]:
        out = {}
        for t in _get(f"{self.base}/v5/market/tickers", category="linear")["result"]["list"]:
            rate, hours, pct = _num(t.get("fundingRate")), _num(t.get("fundingIntervalHour")) or 8, _num(t.get("price24hPcnt"))
            out[t["symbol"]] = {"last": _num(t.get("lastPrice")), "chg_1d": None if pct is None else 100 * pct,
                                "vol_1d": _num(t.get("turnover24h")), "oi": _num(t.get("openInterestValue")),
                                "funding_h": None if rate is None else 100 * rate / hours}
        return out

    def candles(self, sym: str, n: int) -> list[list[float | None]]:
        rows = _get(f"{self.base}/v5/market/kline", category="linear", symbol=sym, interval="5", limit=n)["result"]["list"]
        return [[float(r[0]), float(r[1]), float(r[2]), float(r[3]), float(r[4]), float(r[6]), None] for r in rows[::-1]]

    def open_interest(self, sym: str) -> tuple[float | None, float | None]:
        rows = _get(f"{self.base}/v5/market/open-interest", category="linear", symbol=sym, intervalTime="5min",
                    limit=13)["result"]["list"]  # newest first
        if not rows:
            return None, None
        return None, _pct(_num(rows[0]["openInterest"]), _num(rows[-1]["openInterest"]))


def _pct(now: float | None, then: float | None) -> float | None:
    return None if now is None or not then else 100 * (now / then - 1)


# ── per-venue state and the table ────────────────────────────
class Book:
    def __init__(self, api: Binance | Bybit) -> None:
        self.api = api
        self.universe: list[str] = []
        self.universe_at = -DAY
        self.bars: dict[str, list[list[float | None]]] = {}
        self.oi: dict[str, tuple[float | None, float | None]] = {}
        self.oi_at = -OI_EVERY

    def _update(self, sym: str, now_ms: float) -> None:
        have = self.bars.get(sym) or []
        n = BARS if not have else min(BARS, int((now_ms - have[-1][0]) // STEP_MS) + 2)
        try:
            with binance_budget.bulk():
                new = self.api.candles(sym, n)
        except Exception:  # noqa: BLE001 — one symbol failing keeps its old candles
            return
        merged = {r[0]: r for r in have}
        merged.update({r[0]: r for r in new})
        self.bars[sym] = [merged[t] for t in sorted(merged)][-BARS:]

    def _oi(self, sym: str) -> None:
        with contextlib.suppress(Exception):  # one symbol failing keeps its last open interest
            self.oi[sym] = self.api.open_interest(sym)

    def build(self) -> dict[str, Any]:
        mono = time.monotonic()
        if mono - self.universe_at >= DAY:
            self.universe, self.universe_at = self.api.perps(), mono
        tick = self.api.tickers()
        syms = [s for s in self.universe if s in tick]
        now_ms = time.time() * 1000
        with ThreadPoolExecutor(max_workers=WORKERS) as pool:
            list(pool.map(lambda s: self._update(s, now_ms), syms))
            if mono - self.oi_at >= OI_EVERY and not any(0 <= now_ms / 1000 % DAY - t < 900 for t in BOOKS_TRADE):
                list(pool.map(self._oi, syms))
                self.oi_at = mono
        venue = type(self.api).__name__.upper()  # the chart's symbol for a USDT perpetual: BINANCE:BTCUSDT.P
        rows = [{**r, "ticker": s, "symbol": f"{venue}:{s}.P"} for s in syms
                if (r := row(s, tick[s], self.bars.get(s) or [], self.oi.get(s, (None, None))))]
        return {"venue": type(self.api).__name__.lower(), "source": self.api.source, "universe": len(syms),
                "as_of": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"), "rows": rows}


def _round(v: float | None, sig: int = 6) -> float | None:
    return None if v is None else float(f"{v:.{sig}g}")


def _yz_vol(bars: list[list[float | None]]) -> float | None:
    """Yang-Zhang over the 288 candles of the 24 h window (needs 289: the first one only supplies a previous close)."""
    if len(bars) < BARS:
        return None
    df = pd.DataFrame([b[1:5] for b in bars[-BARS:]], columns=["open", "high", "low", "close"])
    v = float(yang_zhang(df, BARS - 1, BARS_PER_YEAR["5m"]).iloc[-1])
    return v if math.isfinite(v) else None


def row(sym: str, t: dict[str, float | None], bars: list[list[float | None]],
        oi: tuple[float | None, float | None]) -> dict[str, Any] | None:
    last = t["last"]
    if last is None:
        return None
    closes = [b[4] for b in bars]
    hour = bars[-12:]
    vol_1h = sum(b[5] or 0 for b in hour) if len(bars) >= 12 else None
    lo = min(b[3] for b in hour) if hour else None
    trades = [b[6] for b in bars[-3:]]
    spark = closes[-1 - (len(closes) - 1) // 6 * 6::6] if len(closes) > 1 else []  # every 6th candle, ending on the last
    return {
        "symbol": sym, "last": last,
        "trd_15m": sum(trades) if len(trades) == 3 and None not in trades else None,
        "chg_5m": _pct(last, closes[-2]) if len(closes) >= 2 else None,
        "chg_1h": _pct(last, closes[-13]) if len(closes) >= 13 else None,
        "chg_1d": t["chg_1d"],
        "vol_1h": vol_1h, "vol_1d": t["vol_1d"],
        "rvol_1h": vol_1h / (t["vol_1d"] / 24) if vol_1h is not None and t["vol_1d"] else None,
        "oi": t["oi"] if t["oi"] is not None else oi[0], "oi_chg_1h": oi[1],
        "funding_h": t["funding_h"],
        "vlt_1h": _pct(max(b[2] for b in hour), lo) if hour and lo else None,
        "yz_vol": _yz_vol(bars),
        "spark": [_round(c) for c in spark[-SPARK - 1:]],
    }


def _ttl() -> float:
    cfg = yaml.safe_load((ROOT / "config" / "screener.yaml").read_text(encoding="utf-8")) or {}
    return float((cfg.get("refresh_s") or {}).get("crypto", 60))


_apis = {"binance": Binance(), "bybit": Bybit()}
_tables = {v: Lazy(Book(api).build, _ttl(), name=v) for v, api in _apis.items()}


def coin(ticker: str) -> tuple[str, int]:
    """(coin, contract multiplier): 1000SHIBUSDT and SHIB1000USDT -> ("SHIB", 1000), 1MBABYDOGEUSDT -> 1,000,000."""
    b = ticker.removesuffix("USDT")
    if m := re.match(r"^(10{2,}|1M)(?=[A-Z])(.+)$", b):
        return m[2], 1_000_000 if m[1] == "1M" else int(m[1])
    if m := re.match(r"^(.+?)(10{2,})$", b):
        return m[1], int(m[2])
    return b, 1


def same_coin(a: dict[str, Any], b: dict[str, Any]) -> bool:
    """Two rows named alike are one coin only when the price of one coin (not of one contract) agrees too."""
    x, y = a["last"] / coin(a["ticker"])[1], b["last"] / coin(b["ticker"])[1]
    return x > 0 and y > 0 and max(x, y) / min(x, y) <= SAME_PRICE


def merge(binance: list[dict[str, Any]], bybit: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """One row per coin, with the venues that list it. A coin on both keeps Binance's row (symbol and numbers), or
    Bybit's when Binance had no trades today. Numbers are never added up: the venues do not measure the same fields."""
    by_coin: dict[str, dict[str, Any]] = {}
    for r in bybit:
        name = coin(r["ticker"])[0]
        by_coin.setdefault(name, r)
        by_coin.setdefault(ALIASES.get(name, name), r)
    by_ticker = {r["ticker"]: r for r in bybit}
    out, used = [], set()
    for a in binance:
        b = next((x for x in (by_ticker.get(a["ticker"]), by_coin.get(coin(a["ticker"])[0]))
                  if x and x["symbol"] not in used and same_coin(a, x)), None)
        if b is None:
            out.append({**a, "venues": ["binance"]})
            continue
        used.add(b["symbol"])
        main = a if (a.get("vol_1d") or 0) > 0 or not (b.get("vol_1d") or 0) > 0 else b
        out.append({**main, "venues": list(VENUES)})
    return out + [{**b, "venues": ["bybit"]} for b in bybit if b["symbol"] not in used]


def listing(venue: str) -> tuple[list[dict[str, Any]], dict[str, int], dict[str, str]]:
    """(coins, {venue: coins listed}, {venue: error}) read from the exchanges now, without candles. Scans use this: the
    saved table can be a day old and miss a coin listed since."""
    got: dict[str, list[dict[str, Any]]] = {}
    errors: dict[str, str] = {}
    for v in VENUES if venue == ALL else (venue,):
        try:
            with binance_budget.bulk():
                ticks = _apis[v].tickers()
                got[v] = [{"ticker": s, "symbol": f"{v.upper()}:{s}.P", "last": ticks[s]["last"], "vol_1d": ticks[s]["vol_1d"]}
                          for s in _apis[v].perps() if s in ticks and ticks[s]["last"]]
        except Exception as e:  # noqa: BLE001 - one venue that cannot be read must not stop the other
            errors[v] = f"{type(e).__name__}: {str(e)[:120]}"
    if not got:
        raise ScreenerError("; ".join(f"{v.title()}: {e}" for v, e in errors.items()))
    # stablecoins, gold tokens and ratio contracts (USDE, PAXG, ETHBTC) are not coins to trade (D-194)
    base = lambda r: r["ticker"].removesuffix("USDT")
    bases = {base(r) for rows in got.values() for r in rows}
    got = {v: [r for r in rows if not cu.not_a_coin(base(r), bases)] for v, rows in got.items()}
    return merge(got.get("binance", []), got.get("bybit", [])), {v: len(r) for v, r in got.items()}, errors


def table(venue: str) -> dict[str, Any]:
    """One venue's table, or ALL: both merged. If one venue cannot be read, ALL shows the other and says so in `error`."""
    if venue != ALL:
        t = _tables[venue].get()
        return {**t, "rows": [{**r, "venues": [venue]} for r in t["rows"]]}

    def read(v: str) -> dict[str, Any] | ScreenerError:
        try:
            return _tables[v].get()
        except ScreenerError as e:
            return e

    with ThreadPoolExecutor(len(VENUES)) as pool:  # a first build takes up to a minute: build both at once
        got = dict(zip(VENUES, pool.map(read, VENUES), strict=True))
    ok = {v: t for v, t in got.items() if isinstance(t, dict)}
    errors = [f"{v.title()}: {t if isinstance(t, ScreenerError) else t['error']}" for v, t in got.items()
              if isinstance(t, ScreenerError) or t.get("error")]
    if not ok:
        raise ScreenerError("; ".join(errors))
    rows = merge(*(ok[v]["rows"] if v in ok else [] for v in VENUES))
    return {"venue": ALL, "source": " + ".join(t["source"] for t in ok.values()), "universe": len(rows),
            "listed": {v: len(t["rows"]) for v, t in ok.items()}, "missing_venues": [v for v in VENUES if v not in ok],
            "as_of": min(t["as_of"] for t in ok.values()), "rows": rows,
            "stale": any(t.get("stale") for t in ok.values()), "error": "; ".join(errors) or None}
