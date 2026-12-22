"""The Screener bot's hunt: scan → hunt setups → trade plan → risk check → gate, then an Opus final call (paper only).

    run(markets)            one pass over IDX and/or crypto; writes data/screener/runs/<run_id>.json and journal lines
    decide(run_id, symbol, call, reason)   the final-call agent's take/skip, written to the journal (code refuses a
                            "take" the pipeline did not clear)

1. Scan: liquidity first (config/screener.yaml → hunter.liquidity), then the most liquid names get bars.
2. Hunt: seven independent confirmations on CLOSED bars only (trend, structure, strategy, volume, level, relative
   strength, volatility). The strategy confirmation counts only for a strategy graded C or better on real data
   (edgewise.backtest.grade); D/F signals are listed but add nothing.
3. Plan: entry, stop, targets, invalidation, R:R, thesis and the strongest case against. A strategy that fired gives its
   own stop and target; otherwise the stop sits under the last confirmed swing and target 1 is the next opposing swing.
4. Risk: edgewise.portfolio.risk.plan (size, lot/tick, R:R, max position) plus portfolio checks against config/risk.yaml
   (open risk, buckets, same-bucket count, daily loss, drawdown halt, IDX long-only with no leverage, crypto leverage),
   counting the paper positions already open in the journal and the ones taken earlier in this run.
5. Gate: one weak signal never trades. A candidate needs trend AND structure, at least `min_confirmations`, a score of
   at least `min_score`, every risk check, and a strategy graded `min_grade_take` or better to reach the final call.
   Anything that clears all but the grade is "watch": tracked on paper so the learning loop sees it, never taken.

The confirmation weights come from edgewise.screener.learn (bounded ±50% around config). Nothing here places an order.
"""

from __future__ import annotations

import json
import math
import re
import time
import uuid
from contextlib import suppress
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import yaml

from edgewise.backtest.metrics import BARS_PER_YEAR
from edgewise.data import breadth
from edgewise.portfolio import leverage as levmod
from edgewise.portfolio import risk as riskmod
from edgewise.screener import trial
from edgewise.screener.crypto import coin
from edgewise.ta import indicators as ind
from edgewise.ta import structure as st
from edgewise.ta import volatility as vol
from edgewise.ta import zones

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "data" / "screener"
RUNS = DATA / "runs"
GRADES = "ABCDF"
TF_S = {"15m": 900, "1h": 3600, "4h": 14400, "1d": 86400}
CONFIRMATIONS = ("trend", "structure", "strategy", "volume", "level", "relative_strength", "volatility")
JKT = ZoneInfo("Asia/Jakarta")


# ── config ───────────────────────────────────────────────────
def config() -> dict[str, Any]:
    cfg = (yaml.safe_load((ROOT / "config" / "screener.yaml").read_text(encoding="utf-8")) or {}).get("hunter") or {}
    if not cfg:
        raise ValueError("config/screener.yaml has no `hunter:` block.")
    return cfg


def _limits() -> dict[str, Any]:
    return yaml.safe_load((ROOT / "config" / "risk.yaml").read_text(encoding="utf-8")) or {}


def weights(cfg: dict[str, Any]) -> dict[str, float]:
    defaults = {k: float(v) for k, v in (cfg.get("confirmations") or {}).items() if k in CONFIRMATIONS}
    try:
        from edgewise.screener import learn
        return learn.weights(defaults)
    except Exception:  # noqa: BLE001  no learned weights yet (or the file is unreadable): the config defaults
        return defaults


def grade_ok(grade: str | None, floor: str) -> bool:
    return grade is not None and grade in GRADES and GRADES.index(grade) <= GRADES.index(floor)


# ── bars ─────────────────────────────────────────────────────
def closed_only(df: pd.DataFrame, tf: str, market: str, now: float) -> pd.DataFrame:
    """Drop a bar still forming at `now`. IDX daily bars close at 16:00 Jakarta (15 minutes of slack for the feed)."""
    if df.empty:
        return df
    last = df.index[-1]
    if market == "idx" and tf == "1d":
        today = datetime.fromtimestamp(now, JKT)
        session_over = (today.hour, today.minute) >= (16, 15)
        if last.date() > today.date() or (last.date() == today.date() and not session_over):
            return df.iloc[:-1]
        return df
    opened = pd.Timestamp(last).tz_localize("UTC") if pd.Timestamp(last).tzinfo is None else pd.Timestamp(last)
    return df.iloc[:-1] if opened.timestamp() + TF_S[tf] > now else df


def _bars_crypto(symbol: str, tf: str, n: int, now: float) -> pd.DataFrame:
    from edgewise.data.market import load_ohlcv
    start = datetime.fromtimestamp(now - TF_S[tf] * n * 1.1, UTC).strftime("%Y-%m-%d")
    return closed_only(load_ohlcv(symbol, tf, start=start), tf, "crypto", now)


def _bars_idx(tickers: list[str], now: float) -> dict[str, pd.DataFrame]:
    from edgewise.screener import stocks
    raw = stocks.fetch([stocks.yf_symbol("idx", t) for t in tickers])
    out = {}
    for t in tickers:
        try:
            df = raw[stocks.yf_symbol("idx", t)] if isinstance(raw.columns, pd.MultiIndex) else raw
        except KeyError:
            continue
        df = df.rename(columns=str.lower).dropna(subset=["close"])
        if len(df):
            out[t] = closed_only(df[["open", "high", "low", "close", "volume"]], "1d", "idx", now)
    return out


# ── 1. scan ──────────────────────────────────────────────────
def scan_idx(cfg: dict[str, Any], now: float) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    from edgewise.screener import stocks
    uni = stocks.universe("idx")
    bars = _bars_idx([u["ticker"] for u in uni], now)
    floor = float(cfg["liquidity"]["idx_min_value"])
    rows = []
    for u in uni:
        df = bars.get(u["ticker"])
        if df is None or len(df) < 60:
            continue
        value20 = float((df["close"] * df["volume"]).iloc[-20:].mean())
        rows.append({"symbol": f"IDX:{u['ticker']}", "name": u["name"], "market": "idx", "tf": "1d",
                     "bars": df, "liquidity": value20, "liquid": value20 >= floor})
    liquid = sorted((r for r in rows if r["liquid"]), key=lambda r: -r["liquidity"])[: int(cfg["shortlist"]["idx"])]
    return liquid, {"universe": len(uni), "with_bars": len(rows), "liquid": sum(r["liquid"] for r in rows),
                    "shortlisted": len(liquid), "floor": floor, "currency": "IDR", "missing": len(uni) - len(rows)}


def scan_crypto(cfg: dict[str, Any], now: float) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    from edgewise.screener import crypto
    venue = str(cfg.get("crypto_venue", "binance"))
    table = crypto.table(venue)["rows"]
    floor = float(cfg["liquidity"]["crypto_min_vol_1d"])
    liquid = sorted((r for r in table if (r.get("vol_1d") or 0) >= floor), key=lambda r: -(r.get("vol_1d") or 0))
    short = liquid[: int(cfg["shortlist"]["crypto"])]
    tf, out, failed = cfg["timeframe"]["crypto"], [], []
    for r in short:
        spot = r["symbol"].removesuffix(".P")  # strategies were tested on spot bars; perps share the price
        try:
            df = _bars_crypto(spot, tf, 400, now)
        except Exception:  # noqa: BLE001  a perp-only coin (1000PEPE) has no spot pair: use the perp's own bars
            try:
                spot = r["symbol"] if r["symbol"].endswith(".P") else spot + ".P"
                df = _bars_crypto(spot, tf, 400, now)
            except Exception as e:  # noqa: BLE001  one missing market never stops the scan
                failed.append(f"{r['symbol']}: {type(e).__name__}")
                continue
        if len(df) >= 60:
            out.append({"symbol": spot, "name": spot.partition(":")[2], "market": "crypto", "tf": tf, "bars": df,
                        "liquidity": float(r.get("vol_1d") or 0), "liquid": True})
    return out, {"universe": len(table), "liquid": len(liquid), "shortlisted": len(out), "floor": floor,
                 "currency": "USDT", "failed": failed[:10], "venue": venue}


# ── 2. hunt ──────────────────────────────────────────────────
def _confirmed(x: pd.Series, n: int, kind: str) -> list[float]:
    return [float(v) for v in st._pivots(x, n, kind).dropna().tolist()]


def confirmations(df: pd.DataFrame, side: str, cfg: dict[str, Any], bench_ret: float | None) -> dict[str, Any]:
    """The six chart confirmations for one side on the last closed bar (the strategy one is added by hunt)."""
    c = df["close"]
    last = float(c.iloc[-1])
    ema50, ema200 = ind.ema(c, 50), ind.ema(c, 200)
    a = float(ind.atr(df, 14).iloc[-1])
    up = side == "long"
    sgn = 1 if up else -1
    trend = bool(len(c) >= 210 and sgn * (last - ema200.iloc[-1]) > 0 and sgn * (ema50.iloc[-1] - ema200.iloc[-1]) > 0
                 and sgn * (ema50.iloc[-1] - ema50.iloc[-11]) > 0)
    highs, lows = _confirmed(df["high"], 3, "high"), _confirmed(df["low"], 3, "low")
    if up:
        structure = len(highs) >= 2 and len(lows) >= 2 and highs[-1] > highs[-2] and lows[-1] > lows[-2]
    else:
        structure = len(highs) >= 2 and len(lows) >= 2 and highs[-1] < highs[-2] and lows[-1] < lows[-2]
    v = df["volume"].astype(float)
    avg20 = float(v.iloc[-21:-1].mean()) if len(v) > 21 else float("nan")
    rvol = float(v.iloc[-1]) / avg20 if avg20 and math.isfinite(avg20) else float("nan")
    rvol3 = float(v.iloc[-3:].mean()) / avg20 if avg20 and math.isfinite(avg20) else float("nan")
    volume = bool((math.isfinite(rvol) and rvol >= 1.5) or (math.isfinite(rvol3) and rvol3 >= 1.3))
    tail = slice(-2, None)  # the last two closed bars
    if up:
        hits = {"order block": zones.in_ob_bull(df), "demand": zones.in_demand(df), "FVG": st.in_fvg_bull(df),
                "support": zones.near_support(df), "golden zone": zones.golden_zone(df)}
    else:
        hits = {"order block": zones.in_ob_bear(df), "supply": zones.in_supply(df), "FVG": st.in_fvg_bear(df),
                "resistance": zones.near_resistance(df), "golden zone": zones.golden_zone(df, direction="down")}
    at_level = [k for k, s in hits.items() if bool(s.iloc[tail].fillna(False).astype(bool).any())]
    ret20 = last / float(c.iloc[-21]) - 1 if len(c) > 21 else float("nan")
    rs = bool(math.isfinite(ret20) and bench_ret is not None and math.isfinite(bench_ret) and sgn * (ret20 - bench_ret) > 0)
    atr_pct = 100 * a / last if last else float("nan")
    # volatility regime: Yang-Zhang (drift- and gap-robust) over 20 bars, ranked within the symbol's own last 250 bars
    # (a year of IDX days, about 42 days of 4h crypto bars)
    yz = vol.yang_zhang(df, 20, float(df.attrs.get("ppy", 365)))
    yz_now = float(yz.iloc[-1]) if len(yz) else float("nan")
    hist = yz.iloc[-250:].dropna()
    yz_pct = float(100 * (hist < yz_now).mean()) if len(hist) >= 100 and math.isfinite(yz_now) else float("nan")
    lo, hi = cfg["volatility_regime"]
    return {
        "flags": {"trend": trend, "structure": bool(structure), "volume": volume, "level": bool(at_level),
                  "relative_strength": rs, "volatility": bool(math.isfinite(yz_pct) and lo <= yz_pct <= hi)},
        "facts": {"close": last, "ema50": float(ema50.iloc[-1]), "ema200": float(ema200.iloc[-1]), "atr": a,
                  "atr_pct": atr_pct, "yz_vol": yz_now, "yz_pct": yz_pct, "rvol": rvol, "rvol3": rvol3, "levels": at_level, "ret20_pct": 100 * ret20,
                  "bench_ret20_pct": None if bench_ret is None else 100 * bench_ret,
                  "swing_highs": highs[-2:], "swing_lows": lows[-2:]},
    }


def strategies_for(market: str, grades: list[dict[str, Any]], retired: bool = False,
                   stop_entries: bool = True) -> list[dict[str, Any]]:
    """Strategy specs for this market that are still alive (not idea, rejected or retired), with their grade.
    `retired`: the rejected and retired ones instead (only the scan's watch-only list reads these).
    `stop_entries` False: leave out buy-stop strategies too, for a caller whose plan can only enter at the close."""
    by_spec = {g["spec"]: g for g in grades}
    out = []
    for p in sorted((ROOT / "strategies").glob("*.yaml")):
        if p.name.startswith("_"):
            continue
        d = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
        dead = d.get("status") in ("rejected", "retired")
        if d.get("market") != market or d.get("status") == "idea" or dead != retired:
            continue
        # shortcut: entry.limit / entry.confirm run only in the backtest; scanned here they would fire as plain market
        # entries, so a strategy with an `entry:` block is left out of live scans until the scan can place them (D-138)
        # Since D-165 one kind is placed: entry.stop on IDX daily bars (scan.evaluate plans the order, the paper broker
        # carries it and counts its sessions). Other markets and bar sizes wait until their session count is checked.
        entry = d.get("entry")
        placed = stop_entries and market == "idx" and d.get("timeframe") == "1d" and set(entry or {}) == {"stop"}
        if entry and not placed and not retired:
            continue
        rel = p.relative_to(ROOT).as_posix()
        out.append({"spec": rel, "name": d.get("name", p.stem), "tf": d.get("timeframe"), "grade_info": by_spec.get(rel)})
    return out


def strategy_signal(spec_path: str, df: pd.DataFrame, side: str, lookback: int,
                    state: dict[str, Any] | None = None) -> dict[str, Any] | None:
    """Did this strategy fire `side` on one of the last `lookback` closed bars? Its own stop and target if so.
    `state`, when given, receives `rules`: each entry rule with whether it holds on the last bar."""
    from edgewise.strategies.spec import build_signals, load_spec, target_distance
    spec = load_spec(ROOT / spec_path)
    if breadth.used_by(spec.raw):  # a live signal needs today's market breadth (data/breadth.py); stale rows read NaN
        with suppress(Exception):
            breadth.ensure(spec.market if spec.market in breadth.TZ else "idx")
    if (side == "long" and spec.long is None) or (side == "short" and spec.short is None):
        return None
    sig = build_signals(spec, df)
    if state is not None:
        state["rules"] = [(r, bool(sig[f"{side}_rule::{k}"].iloc[-1])) for k, r in enumerate(getattr(spec, side).rules)]
    fired = sig[f"{side}_entry"].iloc[-lookback:].fillna(False).astype(bool)
    if not fired.any():
        return None
    close = float(sig["close"].iloc[-1])
    dist = float(sig["stop_dist" if side == "long" else "stop_dist_short"].iloc[-1])
    if not (math.isfinite(dist) and dist > 0):
        return None
    tgt = target_distance(spec.exit.get("target", {}), dist, close, float(ind.atr(df, 14).iloc[-1]))
    return {"bars_ago": int(lookback - 1 - np.flatnonzero(fired.to_numpy())[-1]), "stop_dist": dist,
            "target_dist": tgt if math.isfinite(tgt) else None, "confluence": float(sig[f"{side}_score"].iloc[-1])}


# ── 3. plan ──────────────────────────────────────────────────
def build_plan(c: dict[str, Any], side: str, facts: dict[str, Any], sig: dict[str, Any] | None,
               cfg: dict[str, Any], tick: float) -> dict[str, Any] | None:
    entry, a = facts["close"], facts["atr"]
    up = side == "long"
    sgn = 1 if up else -1
    if sig:
        stop = entry - sgn * sig["stop_dist"]
        how = "the strategy's own stop rule"
    else:
        swing = facts["swing_lows"][-1] if up and facts["swing_lows"] else (
            facts["swing_highs"][-1] if not up and facts["swing_highs"] else None)
        # a structural stop only when the swing is near (0.5 to 3 ATR); a far swing makes a stop nobody would hold
        near = swing is not None and 0.5 * a <= sgn * (entry - swing) <= 3 * a
        stop = swing - sgn * 0.25 * a if near else entry - sgn * 1.5 * a
        how = ("under the last confirmed swing" if up else "above the last confirmed swing") if near else \
            "1.5 ATR away (no confirmed swing within 3 ATR)"
    stop = _tick(stop, tick, down=up)
    risk = abs(entry - stop)
    if not (risk > 0 and sgn * (entry - stop) > 0):
        return None
    opposing = [h for h in facts["swing_highs"] if h > entry] if up else [lo for lo in facts["swing_lows"] if lo < entry]
    if sig and sig["target_dist"]:
        t1 = entry + sgn * sig["target_dist"]
        t1_why = "the strategy's target"
    elif opposing:
        t1 = min(opposing) if up else max(opposing)
        t1_why = "the next confirmed swing (opposing liquidity)"
    else:
        t1 = entry + sgn * 2 * risk
        t1_why = "2R (no confirmed swing beyond entry)"
    t1 = _tick(t1, tick, down=not up)
    t2 = _tick(entry + sgn * max(3 * risk, abs(t1 - entry) * 1.5), tick, down=not up)
    rr = abs(t1 - entry) / risk
    bars = int(cfg["max_bars"].get(c["tf"], 20))
    return {"entry": entry, "stop": stop, "targets": [t1, t2], "rr": round(rr, 2), "max_bars": bars,
            "risk_per_unit": risk, "entry_type": "close", "stop_from": how, "target_from": t1_why,
            "invalidation": (f"A close {'below' if up else 'above'} {stop:g} ({how}), or no fill within {bars} bars"
                             f" of {c['tf']}.")}


def _tick(x: float, tick: float, down: bool) -> float:
    if tick <= 0:
        return float(f"{x:.6g}")
    q = x / tick
    return round((math.floor(q + 1e-9) if down else math.ceil(q - 1e-9)) * tick, 8)  # the 1e-9 absorbs float noise on exact ticks


def idx_tick(price: float) -> float:
    """IDX price fractions (tick size by price band)."""
    return 1 if price < 200 else 2 if price < 500 else 5 if price < 2000 else 10 if price < 5000 else 25


# ── 4. risk ──────────────────────────────────────────────────
BUCKET_MAJORS = {"BTC", "ETH"}


def bucket_of(symbol: str, market: str) -> str:
    if market == "idx":
        return "idx_stocks"
    if market in ("us", "forex"):
        return {"us": "us_stocks", "forex": "forex"}[market]
    if market == "commodity":
        return "commodities"
    base = symbol.partition(":")[2].removesuffix(".P")
    for q in ("USDT", "USDC", "USD"):
        base = base.removesuffix(q)
    return "crypto_majors" if base in BUCKET_MAJORS else "crypto_alts"


def open_book(entries: list[dict[str, Any]], equity: dict[str, float], now: float) -> dict[str, Any]:
    """Open paper positions (effective takes without an outcome) and the paper equity path per market."""
    opened, realised = [], {m: [] for m in equity}
    for e in entries:
        call = (e.get("final") or {}).get("call") or ("take" if e.get("tier") == "take" else "skip")
        if call != "take" or not e.get("plan"):
            continue
        if e.get("outcome") is None:
            opened.append(e)
        else:
            realised.setdefault(e["market"], []).append((e["outcome"].get("resolved_t") or e["t"], e["outcome"]["r"],
                                                         e["plan"].get("loss_at_stop") or 0.0))
    dd, day = {}, {}
    today = datetime.fromtimestamp(now, UTC).date()
    for m, rows in realised.items():
        eq = peak = float(equity.get(m, 0) or 0)
        worst, lost_today = 0.0, 0.0
        for t, r, loss in sorted(rows):
            eq += r * loss
            peak = max(peak, eq)
            worst = max(worst, 100 * (peak - eq) / peak if peak else 0)
            if datetime.fromtimestamp(t, UTC).date() == today and r < 0:
                lost_today += -r * loss
        dd[m] = round(100 * (peak - eq) / peak, 2) if peak else 0.0
        day[m] = round(100 * lost_today / float(equity.get(m) or 1), 2)
    return {"open": opened, "drawdown_pct": dd, "lost_today_pct": day}


def asset(symbol: str) -> str:
    """What a position is really on. A coin is one asset whatever its exchange, contract, dollar coin or multiplier:
    BINANCE:PEPEUSDT and BYBIT:1000PEPEUSDT.P are both PEPE. Any other symbol, DEX addresses included, is itself."""
    if riskmod.market_of(symbol) != "crypto" or symbol.upper().startswith("DEX:"):
        return symbol
    ticker = symbol.split(":")[-1].upper().removesuffix(".P")
    return coin(re.sub(r"(?<=.)(USDT|USDC|FDUSD|BUSD|USD)$", "", ticker))[0]


def risk_check(c: dict[str, Any], side: str, plan: dict[str, Any], equity: float, book: dict[str, Any],
               taken: list[dict[str, Any]], limits: dict[str, Any], leverage: float | None = None,
               portfolio: bool = True, risk_pct: float | None = None) -> dict[str, Any]:
    """Per-trade checks from portfolio.risk.plan, then the portfolio checks against config/risk.yaml.

    `leverage` (the paper broker's margin trades, D-108): the position-size and bucket caps count margin (value ÷
    leverage), the leverage must be within the max for its size (portfolio/leverage.py), the margin in use must fit
    the equity, and the stop must trigger before liquidation. None keeps the notional checks (the screener's hunt).
    `portfolio=False` (the paper broker, Rassam 2026-11-29, D-108): no portfolio limits (exposure leverage, open risk,
    buckets, clusters, daily-loss and drawdown halts), no minimum reward:risk and no limit on the margin in use. The
    other per-trade checks and the account mechanics stay: the size, stop, leverage and liquidation, IDX and US cash
    within equity, and one position or order per coin or symbol (never stacked, either side). `risk_pct` sizes the trade below the per-trade limit, never above it."""
    m = c["market"]
    x = float(leverage) if leverage and m in levmod.MARGIN_MARKETS else 1.0  # IDX and US stay cash accounts
    sized = riskmod.plan(c["symbol"], side, plan["entry"], plan["stop"], plan["targets"], equity, x, risk_pct)
    sized["margin"] = sized["position_value"] / x
    checks = [k for k in sized["checks"] if portfolio or k["id"] != "min_reward_risk"]
    acct, pos, buckets = limits["account"], limits["position"], limits.get("buckets") or {}
    peers = [e for e in book["open"] if e["market"] == m] + [t for t in taken if t["market"] == m]
    margined = leverage is not None and m in levmod.MARGIN_MARKETS  # IDX and US stay cash accounts whatever is asked
    size = "margin" if margined else "position_value"  # what the bucket cap counts

    def add(id_: str, label: str, ok: bool, value: Any = None, limit: Any = None) -> None:
        checks.append({"id": id_, "label": label, "pass": bool(ok), "value": value, "limit": limit})

    exposure = sum(p["plan"].get("position_value", 0) for p in peers) + sized["position_value"]
    liq = None
    if margined:
        tier = levmod.tier(c["symbol"], m, sized["position_value"], limits)
        add("max_leverage", f"Leverage within the {tier['source']} max for this size", x <= tier["max"] + 1e-9,
            x, tier["max"])
        liq = levmod.liquidation(side, plan["entry"], sized["qty"], x, tier["mmr"], tier["cum"])
        add("liquidation", "Stop triggers before liquidation", levmod.stop_before_liquidation(side, plan["stop"], liq),
            liq, plan["stop"])
        if portfolio:
            used = sum(p["plan"].get("margin", p["plan"].get("position_value", 0)) for p in peers) + sized["margin"]
            add("margin_used", "Margin in use within equity", used <= equity + 1e-6, round(100 * used / equity, 2), 100)
    elif m in ("idx", "us"):  # cash accounts: no margin
        if m == "idx":
            add("idx_long_only", "IDX trades are long only", side == "long")
        add("no_leverage", f"{m.upper()} exposure stays within equity (no margin)", exposure <= equity + 1e-6,
            round(100 * exposure / equity, 2), 100)
    elif portfolio:
        lev_cap = pos.get(f"max_leverage_{m}", 1)
        add(f"{m}_leverage", f"{m.capitalize()} exposure within max leverage", exposure / equity <= float(lev_cap) + 1e-9,
            round(exposure / equity, 2), lev_cap)
    clash = next((p for p in peers if asset(p["symbol"]) == asset(c["symbol"])), None)
    # value names what blocks it (2026-12-19: "can't paper sell BTC" was an open BTC short the refusal did not name)
    add("duplicate", "No open paper position or order on the same coin or symbol", clash is None,
        clash and " ".join(str(x) for x in (clash["symbol"], clash.get("side"), clash.get("kind")) if x))
    if not portfolio:
        return _risk_out(checks, sized, x, liq)
    open_risk = sum(p["plan"].get("loss_at_stop", 0) for p in peers) + sized["loss_at_stop"]
    add("max_open_risk_pct", "Open risk across positions", 100 * open_risk / equity <= float(acct["max_open_risk_pct"]) + 1e-9,
        round(100 * open_risk / equity, 2), acct["max_open_risk_pct"])
    b = bucket_of(c["symbol"], m)
    same = [p for p in peers if bucket_of(p["symbol"], p["market"]) == b]
    b_value = sum(p["plan"].get(size, p["plan"].get("position_value", 0)) for p in same) + sized[size]
    if b in buckets:
        add("bucket", f"Bucket {b} within its cap", 100 * b_value / equity <= float(buckets[b]) + 1e-9,
            round(100 * b_value / equity, 2), buckets[b])
    # shortcut: the cluster is the bucket, not a correlation cluster; upgrade once pf.metrics computes correlations
    cap = int((limits.get("correlation") or {}).get("max_positions_same_cluster", 3))
    add("cluster", "Positions in the same bucket", len(same) + 1 <= cap, len(same) + 1, cap)
    add("daily_loss", "Daily paper loss under the halt", book["lost_today_pct"].get(m, 0) < float(acct["max_daily_loss_pct"]),
        book["lost_today_pct"].get(m, 0), acct["max_daily_loss_pct"])
    add("drawdown_halt", "Paper drawdown under the halt", book["drawdown_pct"].get(m, 0) < float(acct["drawdown_halt_pct"]),
        book["drawdown_pct"].get(m, 0), acct["drawdown_halt_pct"])
    return _risk_out(checks, sized, x, liq)


def _risk_out(checks: list[dict[str, Any]], sized: dict[str, Any], x: float, liq: float | None) -> dict[str, Any]:
    return {"ok": all(c["pass"] for c in checks), "checks": checks, "qty": sized["qty"], "lots": sized["lots"],
            "position_value": sized["position_value"], "position_pct": sized["position_pct"],
            "loss_at_stop": sized["loss_at_stop"], "currency": sized["currency"],
            "leverage": x, "margin": sized["margin"], "liquidation": liq}


# ── 5. gate + run ────────────────────────────────────────────
def score_of(flags: dict[str, bool], w: dict[str, float]) -> float:
    total = sum(w.values()) or 1.0
    return round(10 * sum(w[k] for k, ok in flags.items() if ok and k in w) / total, 2)


def gate(flags: dict[str, bool], score: float, cfg: dict[str, Any], limits: dict[str, Any]) -> list[str]:
    g = cfg["gate"]
    min_score = max(float(g["min_score"]), float((limits.get("trade_plan") or {}).get("min_confluence_score", 0)))
    why = [f"{k.replace('_', ' ')} is not confirmed (required)" for k in g["must_have"] if not flags.get(k)]
    n = sum(bool(v) for v in flags.values())
    if n < int(g["min_confirmations"]):
        why.append(f"only {n} of {len(flags)} confirmations; at least {g['min_confirmations']} must stack")
    if score < min_score:
        why.append(f"confluence {score:.1f}/10 is below {min_score:g}")
    return why


def _thesis(c: dict[str, Any], side: str, flags: dict[str, bool], facts: dict[str, Any], sig: dict[str, Any] | None) -> str:
    said = {"trend": "trend aligned (price and EMA50 on the right side of EMA200, EMA50 sloping)",
            "structure": "structure confirms (higher highs and higher lows)" if side == "long" else
            "structure confirms (lower highs and lower lows)",
            "volume": f"volume expanding (RVOL {facts['rvol']:.1f})" if math.isfinite(facts["rvol"]) else "volume expanding",
            "level": f"at a level ({', '.join(facts['levels'])})",
            "relative_strength": "stronger than its benchmark over 20 bars" if side == "long" else "weaker than its benchmark",
            "volatility": f"volatility in its normal range (Yang-Zhang {facts['yz_vol']:.0f}%/yr, {facts['yz_pct']:.0f}th "
                          "percentile of its last 250 bars)",
            "strategy": f"strategy signal {sig['bars_ago']} bar(s) ago" if sig else "strategy signal"}
    parts = [said[k] for k, ok in flags.items() if ok]
    return f"{c['symbol']} {side}: " + ("; ".join(parts) if parts else "no confirmation") + "."


def _against(flags: dict[str, bool], plan: dict[str, Any] | None, grade: str | None, cfg: dict[str, Any]) -> str:
    missing = [k.replace("_", " ") for k, ok in flags.items() if not ok]
    bits = []
    if not grade_ok(grade, cfg["gate"]["min_grade_take"]):
        bits.append(f"no strategy graded {cfg['gate']['min_grade_take']} or better backs it (best: {grade or 'none'}), "
                    "so there is no tested edge")
    if missing:
        bits.append("not confirmed: " + ", ".join(missing))
    if plan and plan["rr"] < 2.5:
        bits.append(f"target 1 is only {plan['rr']:.1f}R away ({plan['target_from']})")
    return "; ".join(bits) + "." if bits else "Every confirmation agrees; the case against is a regime change the bars do not show yet."


def run(markets: tuple[str, ...] = ("idx", "crypto"), now: float | None = None, journal: bool = True) -> dict[str, Any]:
    now = float(now or time.time())
    cfg, limits = config(), _limits()
    w = weights(cfg)
    run_id = datetime.fromtimestamp(now, UTC).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid.uuid4().hex[:4]
    from edgewise.screener import learn
    past = learn.load_journal()
    equity = {m: float(cfg["paper_equity"][m]) for m in markets}
    book = open_book(past, equity, now)
    scans, cands, errors = {}, [], []
    for m in markets:
        try:
            rows, stats = (scan_idx if m == "idx" else scan_crypto)(cfg, now)
        except Exception as e:  # noqa: BLE001  one market's data failing must not hide the other
            errors.append(f"{m} scan failed: {type(e).__name__}: {str(e)[:160]}")
            continue
        scans[m] = stats
        cands += _hunt_market(m, rows, cfg, w, now, errors)

    taken: list[dict[str, Any]] = []
    order = {"pass": 0, "fail": 1}
    cands.sort(key=lambda x: (order["pass" if not x["gate_fail"] else "fail"], -x["score"], -x["liquidity"]))
    entries = []
    for c in cands:
        tier, stage, reasons = "skip", "gate", list(c["gate_fail"])
        r = None
        if c["plan"] is None:
            reasons.append("no valid stop could be placed")
        elif not reasons:
            try:
                r = risk_check(c, c["side"], c["plan"], equity[c["market"]], book, taken, limits)
            except ValueError as e:  # portfolio.risk.plan rejects impossible numbers in a plain sentence
                reasons.append(f"risk: {e}")
                r = None
        if r is not None:
            c["plan"].update({"qty": r["qty"], "lots": r["lots"], "position_value": r["position_value"],
                              "position_pct": r["position_pct"], "loss_at_stop": r["loss_at_stop"]})
            if not r["ok"]:
                stage = "risk"
                reasons += [f"risk: {x['label']} ({x['value']} vs {x['limit']})" if x["limit"] is not None
                            else f"risk: {x['label']}" for x in r["checks"] if not x["pass"]]
            elif grade_ok(c["grade"], cfg["gate"]["min_grade_take"]):
                tier, stage = "take", "risk"
                taken.append({"symbol": c["symbol"], "market": c["market"], "plan": c["plan"]})
            else:
                tier, stage = "watch", "gate"
                reasons.append(f"cleared every check but no strategy graded {cfg['gate']['min_grade_take']} or better "
                               f"backs it (best {c['grade'] or 'none'}): paper-tracked, never taken")
        c.update({"tier": tier, "stage": stage, "reasons": reasons, "risk": r,
                  "against": _against(c["flags"], c["plan"], c["grade"], cfg)})
        entries.append({
            "id": f"{run_id}:{c['symbol']}:{c['side']}", "run_id": run_id, "t": int(now), "symbol": c["symbol"],
            "market": c["market"], "side": c["side"], "tf": c["tf"], "signal_t": c["signal_t"], "tier": tier,
            "stage": stage, "final": None, "strategy": c["strategy"], "grade": c["grade"],
            "confirmations": c["flags"], "score": c["score"],
            "trial": c.get("trial") or {},  # signals on trial (screener/trial.py): recorded, never scored
            "plan": None if c["plan"] is None else {k: c["plan"][k] for k in (
                "entry", "stop", "targets", "rr", "max_bars", "risk_per_unit", "loss_at_stop", "position_value")
                if k in c["plan"]},
            "outcome": None})
    if journal and entries:
        # one journal line per setup: a rerun on the same closed bar would count the same case twice in the learning
        seen = {(e["symbol"], e["side"], e.get("signal_t")) for e in past}
        fresh = [e for e in entries if (e["symbol"], e["side"], e["signal_t"]) not in seen]
        if fresh:
            learn.append(fresh)
    sectors = sector_view(cands)
    out = {"run_id": run_id, "t": int(now), "as_of": datetime.fromtimestamp(now, UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
           "paper_only": True, "weights": w, "gate": cfg["gate"], "scan": scans, "errors": errors,
           "summary": {t: sum(c["tier"] == t for c in cands) for t in ("take", "watch", "skip")},
           "book": {"open": len(book["open"]), "drawdown_pct": book["drawdown_pct"], "lost_today_pct": book["lost_today_pct"]},
           "sectors": sectors,
           "candidates": [{k: v for k, v in c.items() if k not in ("bars", "gate_fail")} for c in cands]}
    RUNS.mkdir(parents=True, exist_ok=True)
    from edgewise.core.jsonsafe import sanitize
    path = RUNS / f"{run_id}.json"
    path.write_text(json.dumps(sanitize(out), allow_nan=False), encoding="utf-8")
    out["path"] = path.relative_to(ROOT).as_posix() if path.is_relative_to(ROOT) else str(path)
    return out


def sector_view(cands: list[dict[str, Any]]) -> dict[str, Any] | None:
    """Label IDX candidates with their IDX-IC sector and say when the shortlist is one bet (vault: Sector Contribution).
    A description for sizing: sector moves did not predict the next session out of sample, so nothing is ranked on it.
    Reads the cached sector map only; a hunt never goes to the network for a label."""
    from edgewise.quant import sectors as qs

    if not qs.MAP_FILE.exists():
        return None
    try:
        smap = qs.sector_map()
    except (OSError, ValueError, KeyError):
        return None
    from edgewise.data import notations

    live: dict[str, int] = {}
    for c in cands:
        if c["market"] != "idx":
            continue
        t = c["symbol"].partition(":")[2]
        c["sector"] = smap.get(t, qs.UNCLASSIFIED)
        warn = notations.flags(t)  # reads the cached file only; never the network
        if warn:
            c["exchange_flags"] = warn  # monitoring board or a special notation: a special situation, not a trend pick
        if c["tier"] != "skip":
            live[c["sector"]] = live.get(c["sector"], 0) + 1
    if not live:
        return None
    total = sum(live.values())
    top, n = max(live.items(), key=lambda kv: kv[1])
    note = (f"{n} of {total} IDX names on the shortlist are in {top}: treat them as one bet when sizing."
            if total >= 3 and n / total > 0.5 else "")
    return {"shortlist": dict(sorted(live.items(), key=lambda kv: -kv[1])), "note": note}


def _hunt_market(m: str, rows: list[dict[str, Any]], cfg: dict[str, Any], w: dict[str, float], now: float,
                 errors: list[str]) -> list[dict[str, Any]]:
    """Confirmations, strategy signals and a plan per candidate side; IDX tries long only."""
    if not rows:
        return []
    from edgewise.backtest import grade as gr
    look = int(cfg.get("signal_lookback_bars", 2))
    grades, limits = gr.strategy_grades(), _limits()
    strats = strategies_for(m, grades, stop_entries=False)  # build_plan enters at the close: a buy stop is the scan's
    if m == "crypto":
        bench = next((r for r in rows if r["symbol"].partition(":")[2] in ("BTCUSDT",)), None)
        bdf = bench["bars"] if bench else _bars_crypto("BINANCE:BTCUSDT", rows[0]["tf"], 400, now)
        bench_ret = float(bdf["close"].iloc[-1] / bdf["close"].iloc[-21] - 1)
    else:
        rets = [float(r["bars"]["close"].iloc[-1] / r["bars"]["close"].iloc[-21] - 1) for r in rows if len(r["bars"]) > 21]
        bench_ret = float(np.median(rets)) if rets else None  # the median of the liquid IDX names, a stand-in for IHSG
    out = []
    sig_cache: dict[tuple[str, str], pd.DataFrame] = {}
    trial_ctx = trial.context(m, rows[0]["tf"], bdf["close"] if m == "crypto" else None)
    for r in rows:
        df = r["bars"]
        df.attrs["ppy"] = 242 if m == "idx" else BARS_PER_YEAR[r["tf"]]  # IDX trades ~242 days a year
        df.attrs["symbol"] = r["symbol"]  # like data.market.load_ohlcv: per-stock rules (foreign_net) look it up
        for side in (("long",) if m == "idx" else ("long", "short")):
            try:
                conf = confirmations(df, side, cfg, bench_ret)
            except Exception as e:  # noqa: BLE001
                errors.append(f"{r['symbol']} {side}: {type(e).__name__}: {str(e)[:120]}")
                continue
            flags = conf["flags"]
            best, signals = None, []
            if flags["trend"] or flags["structure"]:  # strategies are evaluated only where the chart could agree
                for s in strats:
                    if m == "idx" and s["tf"] != r["tf"]:
                        continue  # IDX bars are daily only here
                    try:
                        key = (r["symbol"], s["tf"])
                        if key not in sig_cache:
                            sig_cache[key] = df if s["tf"] == r["tf"] else _bars_crypto(r["symbol"], s["tf"], 600, now)
                        sig = strategy_signal(s["spec"], sig_cache[key], side, look)
                    except Exception as e:  # noqa: BLE001  a strategy that cannot run on this symbol is skipped
                        errors.append(f"{r['symbol']} {s['spec']}: {type(e).__name__}: {str(e)[:100]}")
                        continue
                    if sig is None:
                        continue
                    gi = gr.grade_for(s["spec"], r["symbol"], s["tf"], grades, untuned=True) or {}
                    signals.append({"spec": s["spec"], "name": s["name"], "tf": s["tf"], "grade": gi.get("grade"),
                                    "score": gi.get("score"), "tested_here": gi.get("tested_here", False), **sig})
                signals.sort(key=lambda x: (GRADES.index(x["grade"]) if x["grade"] and x["grade"] in GRADES else 9,
                                            -(x["score"] or 0)))
                best = signals[0] if signals else None
            flags["strategy"] = bool(best and grade_ok(best["grade"], "C"))
            flags = {k: flags[k] for k in CONFIRMATIONS}
            score = score_of(flags, w)
            tick = idx_tick(conf["facts"]["close"]) if m == "idx" else 0.0
            use_sig = best if flags["strategy"] else None
            plan = build_plan(r, side, conf["facts"], use_sig, cfg, tick)
            out.append({"symbol": r["symbol"], "name": r["name"], "market": m, "side": side, "tf": r["tf"],
                        "signal_t": int(pd.Timestamp(df.index[-1]).tz_localize("UTC").timestamp()
                                        if pd.Timestamp(df.index[-1]).tzinfo is None else pd.Timestamp(df.index[-1]).timestamp()),
                        "liquidity": r["liquidity"], "flags": flags, "score": score, "facts": conf["facts"],
                        "trial": trial.flags(df, side, trial_ctx),
                        "signals": signals, "strategy": best["spec"] if best else None,
                        "grade": best["grade"] if best else None, "plan": plan,
                        "thesis": _thesis(r, side, flags, conf["facts"], best),
                        "gate_fail": gate(flags, score, cfg, limits)})
    # one row per symbol: the side with the better score (IDX has one side anyway)
    best_side: dict[str, dict[str, Any]] = {}
    for c in out:
        if c["symbol"] not in best_side or c["score"] > best_side[c["symbol"]]["score"]:
            best_side[c["symbol"]] = c
    return list(best_side.values())


# ── final call ───────────────────────────────────────────────
def decide(run_id: str, symbol: str, call: str, reason: str, now: float | None = None) -> dict[str, Any]:
    """Record the final call. A take is refused unless the pipeline cleared the candidate (tier take)."""
    from edgewise.screener import learn
    call = call.strip().lower()
    if call not in ("take", "skip"):
        raise ValueError("The call must be 'take' or 'skip'.")
    if not reason.strip():
        raise ValueError("Give the reason for the call.")
    path = RUNS / f"{run_id}.json"
    if not path.is_file() or "/" in run_id:
        raise ValueError(f"No hunt run {run_id}.")
    cands = [c for c in json.loads(path.read_text(encoding="utf-8"))["candidates"] if c["symbol"].upper() == symbol.upper()]
    if not cands:
        raise ValueError(f"No candidate {symbol} in run {run_id}.")
    c = cands[0]
    entries = learn.load_journal()
    # the journal keeps one line per setup (symbol, side, closed bar), which an earlier run may have written
    hits = [e for e in entries if (e["symbol"], e["side"], e.get("signal_t")) == (c["symbol"], c["side"], c["signal_t"])]
    if not hits:
        raise ValueError(f"{symbol} from run {run_id} is not in the journal (was the run made with --no-journal?).")
    e = hits[-1]
    if call == "take" and e["tier"] != "take":
        raise ValueError(f"Refused: the pipeline did not clear {e['symbol']} (tier {e['tier']}: "
                         "a weak or untested setup can never be taken).")
    e["final"] = {"call": call, "reason": reason.strip()[:600], "t": int(now or time.time())}
    e["stage"] = "final"
    learn.save_journal(entries)
    return {"id": e["id"], "symbol": e["symbol"], "side": e["side"], "final": e["final"], "paper_only": True}


def compact(out: dict[str, Any], limit: int = 15) -> dict[str, Any]:
    """The CLI's view of a run: enough for the final call; the full file is at `path`."""
    keep = ("symbol", "sector", "exchange_flags", "side", "tf", "tier", "stage", "score", "flags", "grade", "strategy", "thesis", "against",
            "reasons", "plan")
    rows = [{k: c.get(k) for k in keep} for c in out["candidates"] if c["tier"] != "skip"]
    rows += [{k: c.get(k) for k in ("symbol", "side", "tier", "score", "reasons")} for c in out["candidates"]
             if c["tier"] == "skip"][: max(0, limit - len(rows))]
    return {k: out[k] for k in ("run_id", "as_of", "paper_only", "summary", "scan", "book", "errors", "path")} | {
        "sectors": out.get("sectors"), "candidates": rows, "note": "Read `path` for every candidate's facts, signals and risk checks."}


def last_run() -> Path | None:
    files = sorted(RUNS.glob("*.json"))
    return files[-1] if files else None

