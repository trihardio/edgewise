"""Home quote panel from free daily bars: day stats, IDX price limits (ARA/ARB), key levels, recent sessions.

The Stockbit layout this copies has an order book, running trade, broker and foreign-flow figures. Those need a
paid exchange feed, so Rassam asked (2026-11-24) to replace them with free data: everything here is computed from
the same daily OHLCV the chart already loads (yfinance for stocks, ccxt for crypto). IDX limits come from the
bands in config/markets.yaml.
"""

from __future__ import annotations

import math
from datetime import UTC, datetime
from typing import Any

import pandas as pd

from lemma.data import do_not_hold
from lemma.data.instruments import MARKET_OF_PREFIX
from lemma.data.market import CEX
from lemma.ta.indicators import atr
from lemma.ta.structure import _pivots

SIDE_MAX = 6  # levels shown on each side of the last price
MERGE_PCT = 0.15  # levels closer together than this (% of the last price) become one row
SWING_N, SWING_BARS = 3, 120  # confirmed daily pivots (3 bars each side) from the last ~6 months
HISTORY = 10  # recent sessions listed


def market_of(symbol: str) -> str:
    prefix = symbol.partition(":")[0].upper()
    return ("idx" if prefix == "IDX" else "crypto" if prefix in CEX or prefix == "SYNTH"
            else MARKET_OF_PREFIX.get(prefix, "us"))


# ── IDX price grid and auto rejection ────────────────────────
def idx_tick(price: float, bands: list[dict[str, Any]]) -> float:
    for b in bands:
        if b["below"] is None or price < b["below"]:
            return float(b["tick"])
    raise ValueError("tick_size_bands must end with a band whose `below` is null")


def _on_grid(p: float, bands: list[dict[str, Any]], down: bool) -> float:
    """Snap a raw limit to a price that can trade: down for ARA, up for ARB, so the limit never overshoots."""
    t = idx_tick(p, bands)
    q = round(p / t, 9)  # 6810 / 25 must stay 272.4, not 272.39999
    return (math.floor(q) if down else math.ceil(q)) * t


def active_auto_rejection(ar: dict[str, Any], today: str | None = None) -> dict[str, Any]:
    """The ARA/ARB rule set in force on `today` (ISO date): `ar` itself, or `ar["next"]` from its `valid_from`.
    shortcut: the date is UTC, so on the eve of a switch date "next session" limits still use the old set."""
    today = today or datetime.now(UTC).date().isoformat()
    nxt = ar.get("next")
    cur = nxt if nxt and today >= str(nxt["valid_from"]) else ar
    return {"bands": cur["bands"], "valid_until": str(cur.get("valid_until") or ""),
            "provisional": bool(cur.get("provisional"))}


def idx_limits(ref: float, idx_cfg: dict[str, Any], today: str | None = None) -> dict[str, Any]:
    """ARA / ARB for a session whose reference price (previous close) is `ref`."""
    today = today or datetime.now(UTC).date().isoformat()
    ar, ticks = active_auto_rejection(idx_cfg["auto_rejection"], today), idx_cfg["tick_size_bands"]
    band = next(b for b in ar["bands"] if b["max"] is None or ref <= b["max"])
    ara = ref * (1 + band["ara_pct"] / 100) if "ara_pct" in band else ref + band["ara_rp"]
    arb = ref * (1 - band["arb_pct"] / 100) if "arb_pct" in band else ref - band["arb_rp"]
    valid = ar["valid_until"]  # "" = no end date announced
    return {"ref": ref, "ara": _on_grid(ara, ticks, down=True), "arb": max(1.0, _on_grid(arb, ticks, down=False)),
            "tick": idx_tick(ref, ticks), "valid_until": valid, "provisional": ar["provisional"],
            "stale": bool(valid) and today > valid}


# ── levels ───────────────────────────────────────────────────
def _candidates(df: pd.DataFrame) -> list[tuple[float, str]]:
    last, prev = df.iloc[-1], df.iloc[-2]
    year = df[df.index > df.index[-1] - pd.Timedelta(days=365)]
    out = [(last["high"], "Day high"), (last["low"], "Day low"),
           (prev["high"], "Prev day high"), (prev["low"], "Prev day low"),
           (df["high"].iloc[-5:].max(), "5-day high"), (df["low"].iloc[-5:].min(), "5-day low"),
           (df["high"].iloc[-20:].max(), "20-day high"), (df["low"].iloc[-20:].min(), "20-day low"),
           (year["high"].max(), "52-week high"), (year["low"].min(), "52-week low")]
    recent = df.iloc[-SWING_BARS:]
    out += [(p, "Swing high") for p in _pivots(recent["high"], SWING_N, "high").dropna()]
    out += [(p, "Swing low") for p in _pivots(recent["low"], SWING_N, "low").dropna()]
    return [(float(p), label) for p, label in out if pd.notna(p)]


def levels(df: pd.DataFrame) -> dict[str, list[dict[str, Any]]]:
    """Nearest SIDE_MAX levels above and below the last close, both lists highest price first."""
    last = float(df["close"].iloc[-1])
    rows: list[dict[str, Any]] = []
    for p, label in sorted(_candidates(df)):
        if rows and abs(p - rows[-1]["price"]) / last * 100 < MERGE_PCT:
            if label not in rows[-1]["labels"]:
                rows[-1]["labels"].append(label)
            continue
        rows.append({"price": p, "labels": [label]})
    for r in rows:
        r["label"] = " · ".join(r.pop("labels"))
        r["dist_pct"] = 100 * (r["price"] / last - 1)
    above = [r for r in rows if r["price"] > last][:SIDE_MAX]
    below = [r for r in rows if r["price"] <= last][-SIDE_MAX:]
    return {"above": above[::-1], "below": below[::-1]}


# ── the panel ────────────────────────────────────────────────
def build(symbol: str, df: pd.DataFrame, markets_cfg: dict[str, Any], today: str | None = None) -> dict[str, Any]:
    if len(df) < 2:
        raise ValueError(f"{symbol} has fewer than two daily bars")
    market = market_of(symbol)
    last, prev = df.iloc[-1], df.iloc[-2]
    vol = df["volume"]
    novol = market == "forex"  # Yahoo FX bars carry volume 0: show "-", never a fake 0
    avg20 = vol.shift(1).rolling(20, min_periods=5).mean()  # the 20 sessions before each bar
    a = atr(df, 14).iloc[-1]
    year = df[df.index > df.index[-1] - pd.Timedelta(days=365)]
    lot = (markets_cfg.get(market) or {}).get("lot_size", 1) or 1
    change = last["close"] - prev["close"]
    hist = df.iloc[-HISTORY:]
    return {
        "symbol": symbol, "market": market, "t": df.index[-1],
        "last": last["close"], "prev_close": prev["close"], "change": change,
        "change_pct": 100 * change / prev["close"] if prev["close"] else None,
        "stats": {
            "open": last["open"], "high": last["high"], "low": last["low"], "prev_close": prev["close"],
            "volume": None if novol else last["volume"], "lots": last["volume"] / lot if market == "idx" else None,
            # daily volume x typical price: an estimate, the exact traded value needs the tick feed
            "value_est": None if novol else last["volume"] * (last["high"] + last["low"] + last["close"]) / 3,
            "avg_volume_20": None if novol else avg20.iloc[-1],
            "rel_volume": last["volume"] / avg20.iloc[-1] if not novol and avg20.iloc[-1] else None,
            "atr_14": a, "atr_pct": 100 * a / last["close"] if last["close"] else None,
            "high_52w": year["high"].max(), "low_52w": year["low"].min(),
        },
        # IDX only. `session`: limits of the session in the last bar (ref = previous close), for while it trades;
        # `next`: limits of the next session (ref = last close), for once it has closed. The UI picks by the clock.
        "limits": ({"session": idx_limits(float(prev["close"]), markets_cfg["idx"], today),
                    "next": idx_limits(float(last["close"]), markets_cfg["idx"], today)} if market == "idx" else None),
        "levels": levels(df),
        "avoid": do_not_hold.lookup(symbol),
        "history": [{"t": t, "c": r["close"], "chg_pct": 100 * (r["close"] / pc - 1) if pc else None,
                     "v": None if novol else r["volume"], "rel_volume": r["volume"] / av if not novol and av else None}
                    for (t, r), pc, av in zip(hist.iterrows(), df["close"].shift(1).iloc[-HISTORY:],
                                              avg20.iloc[-HISTORY:], strict=True)][::-1],
    }
