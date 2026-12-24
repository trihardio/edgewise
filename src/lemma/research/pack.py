"""Research pack: the numbers behind a Research Analyst report, from free data and plain code (no AI, no tokens).

Rassam's model is a CreepyStocks "Complete Technical Analyst" report (AYAM, 23 Nov 2026). The pack rebuilds each of
its sections in English, with a free stand-in where the original uses paid data:
- price:  last, change, RVOL (volume / its 20-session average including today, as TradingView's Volume MA does:
          AYAM 38.0M / 35.93M = 1.06x, the report's figure), MA20 and MA50 of the close.
- levels: breakout = the high of the 125 sessions before today; targets = 1.272 / 1.618 extensions of that range;
          supports = the MA20-MA50 zone, the 3-month low, the average cost and the bottom of the cost range.
- cost:   Position Cost Distribution (ta/cost_distribution.py). Reproduces the report's 391.72 within 0.1.
- flow:   the report's order flow and "big money" class every real trade by size, which needs the paid running-trade
          feed. Here every 1-minute bar counts as one trade: signed by the tick rule (stocks: up from the previous
          minute = inflow) or by Binance's taker-buy volume (crypto, an exact split), and tiered by its traded value
          (top 10% of minutes = large, next 40% = medium, rest = small). Large-tier net stands in for "big money".
- scenarios, evidence matrix and a 0-10 checklist score from fixed rules (_verdict), so the same data gives the
  same answer.
- forex and commodities (data/instruments.py): Yahoo's currency and index bars have no volume, so those packs hold
  price, levels and scenarios only, and the score counts the factors that exist. A future has volume in contracts
  and no share count: flow is in contracts (no contract size, so no money figure) and there is no cost section.

build() is what the Research Analyst and the UI call; write() saves it to data/cache/packs/ so both read one file.
"""

from __future__ import annotations

import json
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import yaml

from lemma.core.jsonsafe import sanitize
from lemma.data import do_not_hold, instruments
from lemma.data.market import QUOTES, ROOT, DataError, load_ohlcv
from lemma.data.snapshot import idx_tick, market_of
from lemma.ta.cost_distribution import WINDOW, position_cost
from lemma.ta.structure import _pivots

PACKS = ROOT / "data" / "cache" / "packs"
TTL = 300.0  # a pack is rebuilt at most every 5 minutes per symbol
SESSIONS = 5  # sessions of 1-minute flow (Yahoo keeps 7 days of 1-minute bars)
LARGE_Q, MEDIUM_Q = 0.90, 0.50  # minute-value percentiles for the large and medium tiers
RANGE_LOW = 60  # sessions behind the 3-month low
SWING_N = 5  # confirmed daily pivots: 5 bars each side
EXTENSIONS = (1.272, 1.618, 2.0, 2.618)
TIERS = ("large", "medium", "small")

_cache: dict[str, tuple[float, dict[str, Any]]] = {}
_lock = threading.Lock()


@dataclass
class Inputs:
    daily: pd.DataFrame  # lowercase OHLCV, oldest first; the last bar can be today's session in progress
    minutes: pd.DataFrame | None  # close, volume, value [, buy]; tz-aware index in the session's own time zone
    shares: float | None  # turnover base for the cost distribution (stocks: shares outstanding)
    cost_daily: pd.DataFrame | None = None  # bars for the cost distribution when they differ (crypto: Yahoo)
    name: str = ""
    currency: str = ""
    flow_unit: str = ""  # "contracts" when minute values are contracts (futures), "" when they are money
    notes: list[str] = field(default_factory=list)
    sources: list[str] = field(default_factory=list)


# ── loading (network) ────────────────────────────────────────
def _lower(df: pd.DataFrame) -> pd.DataFrame:
    return df.rename(columns=str.lower)[["open", "high", "low", "close", "volume"]].astype(float)


def _load_stock(symbol: str) -> Inputs:
    import yfinance as yf

    prefix = symbol.partition(":")[0]
    ysym = instruments.yahoo_symbol(symbol)  # BBRI.JK, BRK-B, EURUSD=X, GC=F
    macro = instruments.row(symbol) if instruments.is_macro(symbol) else None  # forex or commodity catalogue row
    with ThreadPoolExecutor(3) as ex:  # one Ticker per call: yfinance caches history state on the object
        fd = ex.submit(lambda: yf.Ticker(ysym).history(period="2y", interval="1d", auto_adjust=False))
        fm = ex.submit(lambda: yf.Ticker(ysym).history(period="7d", interval="1m", auto_adjust=False))
        fi = ex.submit(lambda: yf.Ticker(ysym).get_info())
    daily = fd.result()
    if daily is None or daily.empty:
        raise DataError(f"Yahoo Finance has no daily bars for {ysym}.")
    daily = _lower(daily)
    notes: list[str] = []
    minutes = None
    try:
        m = fm.result()
        if m is not None and not m.empty:
            m = _lower(m)
            m = m[m["volume"] > 0]
            if macro and macro["market"] == "commodity":
                # CME/ICE trade date: the session that opens 18:00 New York belongs to the next day
                m.index = m.index + pd.Timedelta(hours=6)
            # futures volume is contracts; price x contracts is not money without the contract size, so tier by contracts
            value = m["volume"] if macro else m["close"] * m["volume"]
            minutes = pd.DataFrame({"close": m["close"], "volume": m["volume"], "value": value})
    except Exception as e:  # noqa: BLE001 - flow is optional; the note says why it is missing
        notes.append(f"No 1-minute bars from Yahoo ({type(e).__name__}), so there is no flow section.")
    try:
        info = fi.result() or {}
    except Exception:  # noqa: BLE001 - Yahoo's info endpoint fails now and then
        info = {}
    # Yahoo sometimes sends the newest session with volume but no close (all of IDX on 23 Nov 2026)
    last = daily.index[-1]
    if pd.isna(daily["close"].iloc[-1]) and minutes is not None:
        day = minutes[minutes.index.date == last.date()]
        if len(day):
            daily.loc[last, "close"] = float(day["close"].iloc[-1])
            notes.append(f"Yahoo has no close yet for {last.date()}; the close shown is that session's last "
                         f"1-minute bar ({day.index[-1]:%H:%M}).")
    shares = None if macro else info.get("sharesOutstanding")
    source = "Yahoo Finance: daily and 1-minute bars (unadjusted), shares outstanding"
    if macro and macro["market"] == "commodity":
        source = f"Yahoo Finance {ysym}: front-month future, daily and 1-minute bars"
        notes += ["A future has no share count, so there is no cost distribution.",
                  "Prices are the front-month contract and jump at each roll, so older levels can be off.",
                  "Flow is in contracts, by exchange trade date (the session opening 18:00 New York counts as the next day)."]
    elif macro:
        source = f"Yahoo Finance {ysym}: daily and 1-minute bars"
        minutes = None
        notes.append("Yahoo's currency and index bars carry no volume, so there is no relative volume, flow or "
                     "cost distribution.")
    elif not shares:
        notes.append("Yahoo gives no share count for this stock, so there is no cost distribution.")
    delay = info.get("exchangeDataDelayedBy")  # Yahoo's own field, in minutes (CME futures: 10 on 2026-11-24)
    if isinstance(delay, (int, float)) and delay > 0:
        notes.append(f"Yahoo's prices for this market are delayed about {delay:g} minutes, so the last bar, levels "
                     "and score describe the market as it was then.")
    name = macro["name"] if macro else info.get("longName") or info.get("shortName") or ""
    return Inputs(daily=daily.dropna(subset=["open", "high", "low", "close"]), minutes=minutes,
                  shares=float(shares) if shares else None, name=name,
                  currency=info.get("currency") or ("IDR" if prefix.upper() == "IDX" else "USD"), notes=notes,
                  sources=[source], flow_unit="contracts" if macro else "")


def _binance_minutes(raw: str, perp: bool, days: int) -> pd.DataFrame:
    from lemma.screener.crypto import _get

    url = "https://fapi.binance.com/fapi/v1/klines" if perp else "https://api.binance.com/api/v3/klines"
    limit = 1500 if perp else 1000
    now = int(time.time() * 1000)
    t = int(pd.Timestamp.now(tz="UTC").normalize().timestamp() * 1000) - (days - 1) * 86_400_000
    rows: list[list[Any]] = []
    while t < now:
        batch = _get(url, symbol=raw.upper(), interval="1m", startTime=t, limit=limit)
        if not batch:
            break
        rows += batch
        t = int(batch[-1][0]) + 60_000
        if len(batch) < limit:
            break
    df = pd.DataFrame({"close": [float(k[4]) for k in rows], "volume": [float(k[5]) for k in rows],
                       "value": [float(k[7]) for k in rows], "buy": [float(k[10]) for k in rows]},
                      index=pd.to_datetime([int(k[0]) for k in rows], unit="ms", utc=True))
    return df[df["volume"] > 0]


def _coin(raw: str) -> tuple[str, int]:
    """BTCUSDT -> (BTC, 1); 1000PEPEUSDT -> (PEPE, 1000): the venue quotes 1,000 coins per unit."""
    base = raw.upper()
    for q in QUOTES:
        if base.endswith(q) and len(base) > len(q):
            base = base[: -len(q)]
            break
    m = re.match(r"^(1000+)(?=[A-Z])", base)
    return (base[m.end():], int(m.group(1))) if m else (base, 1)


def _load_crypto(symbol: str) -> Inputs:
    import yfinance as yf

    prefix, _, ticker = symbol.partition(":")
    perp = ticker.upper().endswith(".P")
    raw = ticker[:-2] if perp else ticker
    start = (datetime.now(UTC) - timedelta(days=730)).strftime("%Y-%m-%d")
    notes: list[str] = []
    sources = [f"{prefix.title()} daily candles (ccxt)"]
    with ThreadPoolExecutor(3) as ex:
        fd = ex.submit(load_ohlcv, symbol, "1d", start)
        fm = ex.submit(_binance_minutes, raw, perp, SESSIONS) if prefix.upper() == "BINANCE" else None
        coin, mult = _coin(raw)
        fy = ex.submit(lambda: yf.Ticker(f"{coin}-USD").history(period="1y", interval="1d", auto_adjust=False))
        fi = ex.submit(lambda: yf.Ticker(f"{coin}-USD").get_info())
    daily = fd.result()
    minutes = None
    if fm is None:
        notes.append(f"{prefix.title()} candles carry no taker-buy split, so there is no flow section (Binance only).")
    else:
        try:
            minutes = fm.result()
            sources.append("Binance 1-minute klines with taker-buy volume")
        except Exception as e:  # noqa: BLE001
            notes.append(f"Binance 1-minute klines failed ({type(e).__name__}), so there is no flow section.")
    cost_daily, shares = None, None
    try:
        y, info = fy.result(), fi.result() or {}
        shares = info.get("circulatingSupply")
        if y is not None and not y.empty and shares:
            y = _lower(y)
            y["volume"] = y["volume"] / y["close"]  # Yahoo crypto volume is in USD: coins traded
            y[["open", "high", "low", "close"]] *= mult
            # Yahoo reuses tickers (ONE-USD is not every ONE): only trust it when its price matches the venue's
            if abs(float(y["close"].iloc[-1]) / float(daily["close"].iloc[-1]) - 1) < 0.05:
                cost_daily = y
                sources.append(f"Yahoo Finance {coin}-USD: all-venue daily volume and circulating supply")
            else:
                notes.append(f"Yahoo's {coin}-USD price does not match {prefix.title()}, so there is no cost "
                             "distribution (probably a different coin).")
    except Exception as e:  # noqa: BLE001 - the cost section is optional; the note says why it is missing
        notes.append(f"Yahoo {coin}-USD failed ({type(e).__name__}), so there is no cost distribution.")
    if cost_daily is None and not any("cost distribution" in n for n in notes):
        notes.append(f"Yahoo has no {coin}-USD supply or history, so there is no cost distribution.")
    return Inputs(daily=daily, minutes=minutes, shares=float(shares) if shares else None, cost_daily=cost_daily,
                  name=coin, currency="USD", notes=notes, sources=sources)


def load(symbol: str) -> Inputs:
    return _load_crypto(symbol) if market_of(symbol) == "crypto" else _load_stock(symbol)


# ── maths (pure) ─────────────────────────────────────────────
def flow(minutes: pd.DataFrame, sessions: int = SESSIONS) -> dict[str, Any] | None:
    m = minutes[minutes["volume"] > 0]
    days = sorted(set(m.index.date))[-sessions:]
    m = m[np.isin(m.index.date, days)]
    if m.empty:
        return None
    if "buy" in m:  # exchange taker split: buy = aggressive buying
        inflow, outflow, method = m["buy"], m["value"] - m["buy"], "taker"
    else:  # tick rule: a minute that closes up on the one before is buying; flat minutes keep the last direction
        sign = np.sign(m["close"].diff()).replace(0, np.nan).ffill().fillna(0)
        inflow, outflow, method = m["value"].where(sign > 0, 0.0), m["value"].where(sign < 0, 0.0), "tick"
    large, medium = float(m["value"].quantile(LARGE_Q)), float(m["value"].quantile(MEDIUM_Q))
    tier = np.where(m["value"] >= large, "large", np.where(m["value"] >= medium, "medium", "small"))
    g = pd.DataFrame({"day": m.index.date, "tier": tier, "in": inflow.to_numpy(), "out": outflow.to_numpy(),
                      "value": m["value"].to_numpy()}).groupby(["day", "tier"])[["in", "out", "value"]].sum()
    rows = []
    for day in days:
        t = {k: {"in": float(g.loc[(day, k), "in"]), "out": float(g.loc[(day, k), "out"])} if (day, k) in g.index
             else {"in": 0.0, "out": 0.0} for k in TIERS}
        rows.append({"date": day.isoformat(), "tiers": t,
                     "value": float(g.loc[day, "value"].sum()) if day in g.index.get_level_values(0) else 0.0,
                     "net": sum(v["in"] - v["out"] for v in t.values()),
                     "large_net": t["large"]["in"] - t["large"]["out"]})
    return {"method": method, "sessions": rows, "large_min": large, "medium_min": medium,
            "large_net_5d": sum(r["large_net"] for r in rows),
            "positive_sessions": sum(r["large_net"] > 0 for r in rows)}


def _rounder(market: str, cfg: dict[str, Any]):
    bands = ((cfg.get("idx") or {}).get("tick_size_bands")) or []
    if market == "idx" and bands:
        return lambda p: round(p / (t := idx_tick(p, bands))) * t
    if market == "us":
        return lambda p: round(p, 2)
    return lambda p: float(f"{p:.6g}")


def _fmt_px(p: float | None, market: str) -> str:
    if p is None:
        return "n/a"
    if market in ("crypto", "forex", "commodity"):
        return f"{p:,.6g}"  # 1.09063, 158.981, 3,634.4
    return f"{p:,.0f}" if market == "idx" and float(p).is_integer() else f"{p:,.2f}"  # IDX: whole ticks, costs 391.72


def _fmt_big(x: float, prefix: str = "") -> str:
    a, sign = abs(x), "-" if x < 0 else ""
    for div, unit in ((1e12, "T"), (1e9, "B"), (1e6, "M"), (1e3, "K")):
        if a >= div:
            return f"{sign}{prefix}{a / div:,.2f}{unit}"
    return f"{sign}{prefix}{a:,.0f}"


def compute(symbol: str, x: Inputs, cfg: dict[str, Any], built_at: str | None = None) -> dict[str, Any]:
    market = market_of(symbol)
    d = x.daily
    if len(d) < 60:
        raise DataError(f"{symbol} has {len(d)} daily bars; the pack needs at least 60.")
    rnd = _rounder(market, cfg)
    px = lambda p: _fmt_px(p, market)
    cur = "Rp" if x.currency == "IDR" else "$" if x.currency in ("USD", "USDT", "USDC") else ""
    money = (lambda v: f"{_fmt_big(v)} contracts") if x.flow_unit else (lambda v: _fmt_big(v, cur))
    lot = float(((cfg.get(market) or {}).get("lot_size")) or 1)
    c, v = d["close"], d["volume"]
    close, prev = float(c.iloc[-1]), float(c.iloc[-2])
    ma20, ma50 = float(c.iloc[-20:].mean()), float(c.iloc[-50:].mean())
    avg20 = float(v.iloc[-20:].mean())  # includes today, like TradingView's Volume MA
    vol = float(v.iloc[-1])
    rvol = vol / avg20 if avg20 else None
    unit = " lots" if lot > 1 else ""
    price = {"close": close, "prev_close": prev, "change_pct": 100 * (close / prev - 1), "volume": vol,
             "avg_volume_20": avg20, "rvol": rvol, "lot_size": lot,
             "value": None if market in ("forex", "commodity") else vol * close,  # contracts x price is not money
             "ma20": ma20, "ma50": ma50, "vs_ma20_pct": 100 * (close / ma20 - 1), "vs_ma50_pct": 100 * (close / ma50 - 1)}

    # range of the 125 sessions before today: its high is the breakout line, its low anchors the extensions
    base = d.iloc[-WINDOW - 1:-1]
    hi, lo = float(base["high"].max()), float(base["low"].min())
    broken = close > hi
    ext = [rnd(lo + k * (hi - lo)) for k in EXTENSIONS]
    targets = [t for t in ext if t > close][:2]
    pcd = position_cost(x.cost_daily if x.cost_daily is not None else d, x.shares or 0)
    if pcd:
        pcd["pct_above"] = 100 * (close / pcd["average"] - 1)  # against the venue's close, not Yahoo's (crypto)
    ma_lo, ma_hi = sorted((rnd(ma20), rnd(ma50)))
    low3m = float(d["low"].iloc[-RANGE_LOW - 1:-1].min())
    supports: list[dict[str, Any]] = []
    if ma_hi < close:
        supports.append({"label": "MA20-MA50 zone", "price": ma_hi, "low": ma_lo})
    else:
        swing = [float(p) for p in _pivots(d["low"].iloc[-WINDOW:], SWING_N, "low").dropna() if p < close]
        if swing:
            supports.append({"label": "Last swing low", "price": rnd(swing[-1])})
    if low3m < close:
        supports.append({"label": "3-month low", "price": rnd(low3m)})
    if pcd and pcd["average"] < close:
        supports.append({"label": "Average cost", "price": pcd["average"]})
    supports.append({"label": "Bottom of cost range" if pcd else "6-month low", "price": pcd["low"] if pcd else lo})
    supports = [s for s in sorted(supports, key=lambda s: -s["price"]) if s["price"] < close]
    kept: list[dict[str, Any]] = []
    for s in supports:  # merge levels within 1% of each other
        if kept and (kept[-1].get("low", kept[-1]["price"]) - s["price"]) / close * 100 < 1:
            kept[-1]["label"] += f" + {s['label'].lower()}"
            continue
        kept.append(s)
    levels = [{"key": f"target{i + 1}", "label": f"Target {i + 1}", "price": t, "kind": "target"}
              for i, t in enumerate(targets)]
    levels.append({"key": "breakout", "label": "6-month high (broken)" if broken else "Breakout level",
                   "price": rnd(hi), "kind": "level"})
    levels.append({"key": "last", "label": "Last", "price": close, "kind": "entry"})
    # below the averages or the cost, those turn into overhead supply
    if ma_hi >= close:
        levels.append({"key": "overhead_ma", "label": "Overhead: MA20-MA50 zone", "price": ma_hi,
                       "low": ma_lo if ma_lo > close else None, "kind": "level"})
    if pcd and pcd["average"] >= close:
        levels.append({"key": "overhead_cost", "label": "Overhead: average cost", "price": pcd["average"],
                       "kind": "level"})
    for i, s in enumerate(kept):
        levels.append({"key": f"support{i + 1}", "label": f"Support {i + 1}: {s['label']}", "price": s["price"],
                       "low": s.get("low"), "kind": "stop" if i == 1 else "level"})
    levels.sort(key=lambda lv: -lv["price"])
    for lv in levels:
        ref = (lv["price"] + lv["low"]) / 2 if lv.get("low") is not None else lv["price"]
        lv["pct"] = 100 * (ref / close - 1)

    fl = flow(x.minutes) if x.minutes is not None else None
    if fl:
        fl["unit"] = x.flow_unit or None
        day = fl["sessions"][-1]
        same = [dd for dd in d.index if dd.date().isoformat() == day["date"]]
        if same and market in ("idx", "us"):  # how much of the stock's day the 1-minute bars hold
            fl["coverage_pct"] = 100 * float(x.minutes[x.minutes.index.date == same[-1].date()]["volume"].sum()) \
                / float(d.loc[same[-1], "volume"]) if d.loc[same[-1], "volume"] else None

    verdict = _verdict(price, levels, pcd, fl, broken, hi, lo, targets, px, money, unit, lot)
    return {
        "symbol": symbol, "name": x.name, "market": market, "currency": x.currency,
        "as_of": d.index[-1].date().isoformat(), "built_at": built_at or datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "price": price, "range": {"high": hi, "low": lo, "sessions": len(base), "broken": broken},
        "levels": levels,
        "cost": {**{k: pcd[k] for k in ("window", "shares", "average", "pct_above", "profit_ratio", "low", "high", "rows")},
                 "as_of": pcd["as_of"].date().isoformat()} if pcd else None,
        "flow": fl, **verdict, "avoid": do_not_hold.lookup(symbol), "notes": x.notes, "sources": x.sources,
        "chart": {"symbol": symbol, "tf": "1d",
                  "levels": [{"label": lv["label"].split(":")[0], "price": lv["price"], "kind": lv["kind"]}
                             for lv in levels if lv["key"] != "last"][:8]},
    }


def _verdict(price, levels, pcd, fl, broken, hi, lo, targets, px, money, unit, lot) -> dict[str, Any]:
    close, ma20, ma50, rvol = price["close"], price["ma20"], price["ma50"], price["rvol"]
    by = {lv["key"]: lv for lv in levels}
    s1, s2 = by.get("support1"), by.get("support2")
    risk = s2 or s1
    sup = [lv for lv in levels if lv["key"].startswith("support")]
    after = [f"{lv['label'].partition(': ')[2].lower()} {px(lv['price'])}" for lv in sup[sup.index(risk) + 1:]] \
        if risk else []
    tgt = " then ".join(px(t) for t in targets) or "no extension above"
    above = (close > ma20) + (close > ma50)
    rows = [
        {"factor": "Structure", "evidence": f"{px(close)} vs MA20 {px(ma20)} and MA50 {px(ma50)}",
         "points": int(above), "reading": ("Weak", "Mixed", "Constructive")[above]},
        {"factor": "Momentum", "evidence": f"6-month high {px(hi)}; targets {tgt}",
         "points": 2 if broken else 1 if close >= (hi + lo) / 2 else 0,
         "reading": "Breakout confirmed" if broken else "Not confirmed yet" if close >= (hi + lo) / 2
         else "Lower half of the range"},
    ]
    if rvol is not None:  # no row for markets without volume (Yahoo's currency bars)
        rows.append({"factor": "Volume", "evidence": f"{_fmt_big(price['volume'] / lot)}{unit} vs 20-session average "
                                                     f"{_fmt_big(price['avg_volume_20'] / lot)}{unit}",
                     "points": 2 if rvol >= 1.5 else 1 if rvol >= 1 else 0, "reading": f"RVOL {rvol:.2f}x"})
    if pcd:
        p = pcd["pct_above"]
        rows.append({"factor": "Cost", "evidence": f"Price {p:+.2f}% vs average cost {px(pcd['average'])}",
                     "points": 2 if p >= 3 else 1 if p > -3 else 0,
                     "reading": "Profit buffer" if p >= 3 else "At cost" if p > -3 else "Holders under water"})
    if fl:
        n, pos, k = fl["large_net_5d"], fl["positive_sessions"], len(fl["sessions"])
        rows.append({"factor": "Large-tier flow", "evidence": f"Net {money(n)} over {k} sessions, {pos} of {k} positive",
                     "points": 2 if n > 0 and pos * 2 > k else 1 if n > 0 else 0,
                     "reading": "Accumulation" if n > 0 and pos * 2 > k else "Mild inflow" if n > 0 else "Distribution"})
    score = round(10 * sum(r["points"] for r in rows) / (2 * len(rows)))  # scaled to the factors this market has
    for r in rows:
        r["tone"] = ("bad", "warn", "good")[r["points"]]
    bias, tone = (("Constructive, confirmed" if broken else "Constructive, conditional"), "good") if score >= 7 \
        else ("Neutral, mixed", "warn") if score >= 4 else ("Weak, defensive", "bad")
    flow_ok = bool(fl and fl["large_net_5d"] > 0)
    confirm = [f"{'Holds' if broken else 'Close'} above {px(hi)}"]
    needs, keeps = [], []  # what a breakout needs beside price, by what this market has
    if rvol is not None:
        confirm.append("RVOL stays above 1.0x")
        needs.append("RVOL above 1.0x")
        keeps.append("volume")
    if fl:
        confirm.append("Large-tier flow stays positive")
        needs.append("positive large-tier flow")
        keeps.append("flow")
    zone = f"{px(s1['low'])}-{px(s1['price'])}" if s1 and s1.get("low") else px(s1["price"]) if s1 else None
    mid = (s1["price"] + s1["low"]) / 2 if s1 and s1.get("low") else s1["price"] if s1 else None
    scenarios = [
        {"name": "Breakout holds" if broken else "Confirmed breakout", "tone": "good",
         "trigger": f"{'Holds' if broken else 'Closes'} above {px(hi)}"
                    + (f" with {' and '.join(needs)}." if needs else "."),
         "route": f"Targets {tgt}"
                  + (f", if {' and '.join(keeps)} keep{'s' if len(keeps) == 1 else ''} up." if keeps else "."),
         "risk": f"A close back below {px(s1['price']) if s1 else px(hi)}"
                 + (" with negative flow" if fl else "") + " delays the move."},
        {"name": "Constructive retest", "tone": "neutral",
         "trigger": f"Price tests {zone} and holds" + (f"; the middle, {px(mid)}, is {100 * (mid / close - 1):+.2f}% "
                                                         "from the last price." if mid else "."),
         "route": f"Reclaim {px(close)}, then retest {px(hi)}.",
         "risk": f"A close below {px(s1.get('low') or s1['price'])} opens "
                 f"{px(s2['price']) if s2 else 'the range low'}."} if s1 else
        # price under every mapped level (a new 6-month low): there is nothing to retest, so say that
        {"name": "Constructive retest", "tone": "neutral",
         "trigger": f"No support is mapped under {px(close)} inside the 6-month range, so there is no level to retest.",
         "route": f"A retest needs a low that holds first; until then only a close above {px(hi)} confirms.",
         "risk": f"The earlier 6-month low, {px(lo)}, is now above the price."},
        {"name": "Risk-off / invalidation", "tone": "bad",
         "trigger": f"A close below {px(risk['price']) if risk else px(lo)} breaks the main support."
                    if risk or close >= lo else f"Price is already under the 6-month low, {px(lo)}: the main support is broken.",
         "route": (f"Next checkpoint: {after[0]}" + (f", then {after[1]}." if len(after) > 1 else ".")) if after
                  else "No mapped support below it inside the 6-month range.",
         "risk": (f"From {px(close)} to {px(risk['price'])} is {risk['pct']:+.2f}%." if risk else "")
                 + (f" Average cost is {100 * (pcd['average'] / close - 1):+.2f}% away." if pcd else "")},
    ]
    side = "above" if close > ma20 and close > ma50 else "below" if close < ma20 and close < ma50 else "between"
    conclusion = (f"Price is {side} {'MA20 and MA50' if side != 'between' else 'its MA20 and MA50'}"
                  + (f" with {'positive' if flow_ok else 'negative'} large-tier flow" if fl else "")
                  + (f". The breakout above {px(hi)} is in; it must hold." if broken
                     else f". Confirmation needs a close above {px(hi)}.")
                  + (f" Below {px(risk['price'])} the structure weakens." if risk else ""))
    rule = (f"Between {px(s1['price'])} and {px(hi)}, wait for a breakout close{' and positive flow' if fl else ''}."
            if s1 and not broken
            else f"No support is mapped under the price: wait for a low that holds, or a close above {px(hi)}."
            if not broken
            else f"Above {px(hi)}, manage against {px(s1['price']) if s1 else px(hi)}.")
    return {"verdict": {"bias": bias, "tone": tone, "score": score, "max": 10, "decision_level": hi,
                        "risk_line": risk["price"] if risk else None, "confirm": confirm, "matrix": rows,
                        "conclusion": conclusion, "rule": rule},
            "scenarios": scenarios}


# ── entry points ─────────────────────────────────────────────
def _markets_cfg() -> dict[str, Any]:
    return yaml.safe_load((ROOT / "config" / "markets.yaml").read_text(encoding="utf-8")) or {}


def build(symbol: str) -> dict[str, Any]:
    """The pack for one symbol (IDX:AYAM, NASDAQ:NVDA, BINANCE:BTCUSDT.P), JSON-safe; cached TTL seconds. Thread-safe."""
    with _lock:
        hit = _cache.get(symbol)
        if hit and time.monotonic() - hit[0] < TTL:
            return hit[1]
    pack = sanitize(compute(symbol, load(symbol), _markets_cfg()))
    with _lock:
        _cache[symbol] = (time.monotonic(), pack)
    return pack


def path_for(symbol: str) -> Path:
    return PACKS / f"{symbol.replace(':', '-').replace('/', '')}.json"


def write(symbol: str) -> Path:
    """build() saved to data/cache/packs/<IDX-AYAM>.json, the file the bot reads and the report window shows."""
    p = path_for(symbol)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(build(symbol), ensure_ascii=False), encoding="utf-8")
    return p


def saved(symbol: str) -> dict[str, Any] | None:
    p = path_for(symbol)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None
