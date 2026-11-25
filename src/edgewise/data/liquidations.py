"""Estimated liquidation map for crypto perpetuals (the "liquidation heatmap"), from free Bybit data.

No exchange publishes where open positions would be liquidated, so every heatmap (Coinglass, Hyblock, TradingView
scripts) is a MODEL. This one, documented in the vault note "Liquidation Heatmap":
1. Every 5-minute rise in open interest opens new contracts, each with one long and one short side, at about the
   bar's typical price (high + low + close) / 3.
2. Leverage is unknown; the new size is spread over LEVERAGE (assumed mix). A position at entry p with leverage L is
   liquidated near p * (1 - 1/L + MM) for a long and p * (1 + 1/L - MM) for a short (MM = maintenance margin).
3. A fall in open interest closes positions; which ones is unknown, so every open level shrinks in proportion.
4. A level is wiped once price trades through it: longs when the low reaches it, shorts when the high does.
The map is causal: the state used at bar t contains only bars before t.

Data: Bybit public v5 API (no key), 5-minute open interest (history back at least 120 days, checked 2026-11-25) and
5-minute klines, cached under data/cache/liq/. Binance keeps only 30 days of 5-minute OI, so it is not used here.
"""

from __future__ import annotations

import json
import time
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from edgewise.data.market import DataError

CACHE = Path(__file__).resolve().parents[3] / "data" / "cache" / "liq"
BYBIT = "https://api.bybit.com/v5/market"
BAR_MS = 5 * 60_000
# assumed leverage mix (share of new open interest); shortcut: a guess shared by public heatmap scripts (10x-100x
# tiers), replace with exchange leverage statistics if a free source appears
LEVERAGE = {10: 0.30, 25: 0.30, 50: 0.25, 100: 0.15}
MM = 0.005  # maintenance margin, ~0.5% on Bybit/Binance BTC and ETH first tiers
STEP = 0.001  # map resolution: 0.1% of price per bin (log scale)


def _get(path: str, params: dict[str, Any]) -> Any:
    url = f"{BYBIT}/{path}?{urllib.parse.urlencode(params)}"
    for wait in (0, 2, 5, 15):  # "Too many visits" (rate limit): back off and ask again
        time.sleep(wait)
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Edgewise"}), timeout=30) as r:
            d = json.loads(r.read())
        if d.get("retCode") == 0:
            return d["result"]["list"]
        if "Too many" not in str(d.get("retMsg")):
            break
    raise DataError(f"Bybit {path}: {d.get('retMsg')}")


def _fetch(kind: str, symbol: str, start: int, end: int) -> pd.DataFrame:
    """Pages of klines (1,000 bars) or open interest (200 points), oldest first."""
    per = 1000 if kind == "kline" else 200
    rows: list[Any] = []
    t = start
    while t < end:
        stop = min(end, t + per * BAR_MS - 1)
        if kind == "kline":
            got = _get("kline", {"category": "linear", "symbol": symbol, "interval": 5, "start": t, "end": stop, "limit": per})
            rows += [[int(x[0]), *map(float, x[1:6])] for x in got]
        else:
            got = _get("open-interest", {"category": "linear", "symbol": symbol, "intervalTime": "5min",
                                         "startTime": t, "endTime": stop, "limit": per})
            rows += [[int(x["timestamp"]), float(x["openInterest"])] for x in got]
        t = stop + 1
        time.sleep(0.35)  # Bybit rate-limited this IP at ~8 requests/s (2026-11-25)
    cols = ["t", "open", "high", "low", "close", "volume"] if kind == "kline" else ["t", "oi"]
    return pd.DataFrame(rows, columns=cols).drop_duplicates("t").sort_values("t").set_index("t")


def bars(symbol: str = "BTCUSDT", days: int = 180) -> pd.DataFrame:
    """5-minute OHLCV + open interest (contracts), cached and topped up; index = bar open time in ms (UTC).
    The newest bar is dropped: it is still forming."""
    CACHE.mkdir(parents=True, exist_ok=True)
    end = (int(time.time() * 1000) // BAR_MS) * BAR_MS
    start = end - days * 86_400_000
    out = []
    for kind in ("kline", "oi"):
        path = CACHE / f"bybit-{symbol}-{kind}.parquet"
        old = pd.read_parquet(path) if path.exists() else pd.DataFrame()
        have_from = int(old.index.min()) if len(old) else end
        have_to = int(old.index.max()) if len(old) else start
        parts = [old]
        if start < have_from:
            parts.append(_fetch(kind, symbol, start, have_from - 1))
        parts.append(_fetch(kind, symbol, max(start, have_to + 1), end))
        df = pd.concat([p for p in parts if len(p)]).sort_index()
        df = df[~df.index.duplicated(keep="last")]
        df.to_parquet(path)
        out.append(df[df.index >= start])
    b = out[0].join(out[1], how="inner")
    if len(b) < 100:
        raise DataError(f"Bybit returned too few 5-minute bars for {symbol}.")
    return b.iloc[:-1]


class LiqMap:
    """Long and short liquidation size (contracts) on a log-price grid; `step` advances one bar."""

    def __init__(self, lo: float, hi: float):
        self.base = np.log(lo)
        self.n = int(np.ceil((np.log(hi) - self.base) / STEP)) + 1
        self.long = np.zeros(self.n)
        self.short = np.zeros(self.n)

    def bin(self, price: float) -> int:
        return int(np.clip(round((np.log(price) - self.base) / STEP), 0, self.n - 1))

    def price(self, i: np.ndarray | int) -> np.ndarray | float:
        return np.exp(self.base + np.asarray(i) * STEP)

    def step(self, high: float, low: float, close: float, d_oi: float, oi_prev: float) -> None:
        # 1. price trades through levels: wipe longs at or above the low, shorts at or below the high
        self.long[self.bin(low):] = 0.0
        self.short[: self.bin(high) + 1] = 0.0
        # 2. open interest change at this bar's typical price
        if d_oi > 0:
            p = (high + low + close) / 3
            for lev, w in LEVERAGE.items():
                self.long[self.bin(p * (1 - 1 / lev + MM))] += d_oi * w
                self.short[self.bin(p * (1 + 1 / lev - MM))] += d_oi * w
        elif d_oi < 0 and oi_prev > 0:
            keep = max(0.0, 1 + d_oi / oi_prev)
            self.long *= keep
            self.short *= keep


def build_map(b: pd.DataFrame) -> tuple[LiqMap, int]:
    """Run the model over every bar; returns the final map and how many bars it saw."""
    m = LiqMap(float(b["low"].min()) * 0.5, float(b["high"].max()) * 1.5)
    h, lo, c, oi = (b[k].to_numpy() for k in ("high", "low", "close", "oi"))
    for t in range(1, len(b)):
        m.step(h[t], lo[t], c[t], oi[t] - oi[t - 1], oi[t - 1])
    return m, len(b)


def snapshot(symbol: str = "BTCUSDT", days: int = 30, band: float = 0.10) -> dict[str, Any]:
    """The current map within +-band of price, in USD notional per 0.1% bin, plus the largest clusters each side."""
    b = bars(symbol, days)
    m, n = build_map(b)
    px = float(b["close"].iloc[-1])
    lo_i, hi_i = m.bin(px * (1 - band)), m.bin(px * (1 + band))
    idx = np.arange(lo_i, hi_i + 1)
    prices = m.price(idx)
    longs, shorts = m.long[idx] * prices, m.short[idx] * prices  # contracts are coins on Bybit linear: x price = USD

    def peaks(v: np.ndarray, side: str) -> list[dict[str, float]]:
        top = np.argsort(v)[::-1][:5]
        return [{"price": float(prices[i]), "usd": float(v[i]), "dist_pct": float(prices[i] / px - 1) * 100, "side": side}
                for i in top if v[i] > 0]

    return {"symbol": symbol, "venue": "Bybit", "price": px, "bars": n, "days": days,
            "as_of": int(b.index[-1]) // 1000 + 300, "leverage": LEVERAGE, "mm": MM,
            "bins": [{"price": float(p), "long_usd": float(a), "short_usd": float(s)} for p, a, s in zip(prices, longs, shorts)
                     if a > 0 or s > 0],
            "long_clusters": peaks(longs, "long"), "short_clusters": peaks(shorts, "short"),
            "candles": [[int(t) // 1000, float(r.open), float(r.high), float(r.low), float(r.close)]
                        for t, r in b.iloc[-288:].iterrows()]}
