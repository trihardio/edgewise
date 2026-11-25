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
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from typing import Any

import pandas as pd
import yaml

from edgewise.backtest.metrics import BARS_PER_YEAR
from edgewise.data.heatmap import ROOT
from edgewise.screener import Lazy
from edgewise.ta.volatility import yang_zhang

VENUES = ("binance", "bybit")
BARS = 289  # 24 h of 5-minute candles plus the one forming
STEP_MS = 300_000
OI_EVERY = 300.0
DAY = 86_400.0
WORKERS = 20  # ~60 req/s: inside Bybit 600 per 5 s and Binance 2,400 weight per minute
SPARK = 48


def _get(url: str, **params: Any) -> Any:
    if params:
        url += "?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Edgewise"}), timeout=15) as r:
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
                and s.get("quoteAsset") == "USDT" and s.get("status") == "TRADING"]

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
                    and i.get("contractType") == "LinearPerpetual"]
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
            if mono - self.oi_at >= OI_EVERY:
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


_tables = {v: Lazy(Book(api).build, _ttl(), name=v) for v, api in (("binance", Binance()), ("bybit", Bybit()))}


def table(venue: str) -> dict[str, Any]:
    return _tables[venue].get()
