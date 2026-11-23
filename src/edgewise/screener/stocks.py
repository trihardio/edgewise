"""Stock screener tables (Screener → IDX / US): LQ45 or the S&P 500 plus the watchlist, from one batched Yahoo
Finance download of a year of daily bars per market (free; refreshed every `refresh_s.stocks` seconds while the
screen is open). Daily bars only: Yahoo has no free intraday feed for 500 symbols a minute, so there are no
5-minute or 1-hour columns here, and no open interest or funding (stocks have neither).

Columns: chg_1d / chg_5d / chg_1m = last close against 1 / 5 / 21 sessions back; gap = today's open against the
previous close; rvol = today's volume against the 20 sessions before; vlt = ATR(14) as % of the last price;
from_high = last price against the 52-week high (Yahoo prices are dividend-adjusted, so old highs read low).
"""

from __future__ import annotations

import logging
import math
from datetime import UTC, datetime
from typing import Any

import pandas as pd
import yaml

from edgewise.data.heatmap import ROOT, load_universe
from edgewise.screener import Lazy
from edgewise.ta.indicators import atr

MARKETS = ("idx", "us")


def _cfg(name: str) -> dict[str, Any]:
    return yaml.safe_load((ROOT / "config" / f"{name}.yaml").read_text(encoding="utf-8")) or {}


def universe(market: str) -> list[dict[str, str]]:
    """Index constituents plus watchlist tickers (bare tickers only; a VENUE:TICKER entry keeps its venue)."""
    rows, _ = load_universe("lq45" if market == "idx" else "sp500")
    out = {r["symbol"]: r["name"] for r in rows}
    for t in (_cfg("markets").get("watchlists") or {}).get(market) or []:
        out.setdefault(str(t).rpartition(":")[2], "")
    return [{"ticker": t, "name": n} for t, n in out.items()]


def yf_symbol(market: str, ticker: str) -> str:
    return f"{ticker}.JK" if market == "idx" else ticker.replace(".", "-")  # Yahoo: BBCA.JK, BRK-B


def fetch(yf_symbols: list[str]) -> pd.DataFrame:
    import yfinance as yf

    logging.getLogger("yfinance").setLevel(logging.CRITICAL)  # it logs every delisted ticker
    return yf.download(yf_symbols, period="1y", interval="1d", group_by="ticker", auto_adjust=True,
                       progress=False, threads=True)


def _pct(a: float, b: float) -> float | None:
    return 100 * (a / b - 1) if b and math.isfinite(a) and math.isfinite(b) else None


def row(market: str, ticker: str, name: str, bars: pd.DataFrame) -> dict[str, Any] | None:
    raw = bars.rename(columns=str.lower)
    df = raw.dropna(subset=["close"])
    if len(df) < 2:
        return None
    # Yahoo sometimes sends the newest session with volume but no prices: keep the last real close, flag the gap
    pending = raw.index[-1] if raw.index[-1] > df.index[-1] and (raw["volume"].iloc[-1] or 0) > 0 else None
    c, v = df["close"], df["volume"].fillna(0)
    last, prev = float(c.iloc[-1]), float(c.iloc[-2])
    avg20 = float(v.iloc[-21:-1].mean()) if len(v) > 2 else 0.0
    a = float(atr(df, 14).iloc[-1]) if len(df) > 14 else float("nan")
    hi = float(df["high"].iloc[-252:].max())
    vol = float(v.iloc[-1])
    return {
        "symbol": f"{'IDX' if market == 'idx' else 'US'}:{ticker}", "ticker": ticker, "name": name,
        "t": df.index[-1], "pending": pending, "last": last,
        "chg_1d": _pct(last, prev),
        "chg_5d": _pct(last, float(c.iloc[-6])) if len(c) > 5 else None,
        "chg_1m": _pct(last, float(c.iloc[-22])) if len(c) > 21 else None,
        "gap": _pct(float(df["open"].iloc[-1]), prev),
        "volume": vol, "lots": vol / 100 if market == "idx" else None,  # IDX lot = 100 shares
        "value": vol * last, "rvol": vol / avg20 if avg20 else None,
        "vlt": 100 * a / last if math.isfinite(a) and last else None,
        "from_high": _pct(last, hi),
        "spark": [float(f"{x:.6g}") for x in c.iloc[-30:]],
    }


def build(market: str) -> dict[str, Any]:
    names = {u["ticker"]: u["name"] for u in universe(market)}
    yf_of = {t: yf_symbol(market, t) for t in names}
    rows, todo = [], dict(yf_of)
    for _attempt in range(2):  # Yahoo's batch drops a few tickers at random (BBCA on 2026-11-24): retry those once
        df = fetch(list(todo.values()))
        for t, sym in list(todo.items()):
            try:
                bars = df[sym] if isinstance(df.columns, pd.MultiIndex) else df
            except KeyError:
                continue
            if r := row(market, t, names[t], bars):
                rows.append(r)
                del todo[t]
        if not todo or len(todo) > 50:
            break
    missing = sorted(todo)
    if not rows:
        raise RuntimeError("Yahoo Finance returned no daily bars for this market.")
    # rows Yahoo sent a newer session for without prices (all of LQ45 on 2026-11-24): the UI says so
    newest = max(max(r["t"], r["pending"] or r["t"]) for r in rows)
    behind = sorted(r["ticker"] for r in rows if r["t"] < newest)
    lists = "LQ45" if market == "idx" else "S&P 500"
    return {"market": market, "source": f"{lists} + watchlist, daily bars from Yahoo Finance (delayed)",
            "universe": len(names), "missing": missing, "behind": behind, "session": newest,
            "as_of": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"), "rows": rows}


_tables = {m: Lazy(lambda m=m: build(m), float((_cfg("screener").get("refresh_s") or {}).get("stocks", 300)), name=m)
           for m in MARKETS}


def table(market: str) -> dict[str, Any]:
    return _tables[market].get()
