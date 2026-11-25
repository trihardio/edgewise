"""The stocks batch filter: skip junk while testing, without lookahead.

Rassam asked (2026-11-25) that stock batches stop testing strategies on junk: stocks under a minimum price, suspended
or untraded ones, and pump-and-dump schemes. Two layers:

1. **Rules on each signal bar** (`filter_rules`): price, average value traded, a zero-volume session (suspended or not
   trading) and a pump state (price doubled off its low recently, or several limit-like up days). They become extra
   entry rules on each stock's copy of the spec, read with only the bars known at that time. A stock is skipped only
   while it fails, never for the whole test: dropping today's bad stocks from the past would hide losses (lookahead).
2. **The pump reviewer** (`agents/pump-review`, a Haiku bot, low credit use): `scan()` lists the stocks the free rule
   flags most (no AI), the bot checks the top ones against news and exchange notices (BEI's UMA and suspension
   announcements) and writes `data/cache/pump_review.json`. Stocks it judges manipulated are left out of a batch
   entirely. That is a judgement made today, so it carries some lookahead; the batch report says so.

The same pump rule, inverted, is the starting point for the pump-and-dump strategy Rassam plans to build later
(memory: pump-profit-mode-later).
"""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pandas as pd
import yaml

from edgewise.core.jsonsafe import sanitize

ROOT = Path(__file__).resolve().parents[3]
CANDIDATES = ROOT / "data" / "cache" / "pump_candidates.json"
REVIEW = ROOT / "data" / "cache" / "pump_review.json"
PANEL = ROOT / "data" / "cache" / "brief" / "idx_daily.parquet"  # the IDX Brief's daily bars, every Jakarta stock


def config(market: str) -> dict[str, Any]:
    cfg = yaml.safe_load((ROOT / "config" / "screener.yaml").read_text(encoding="utf-8")).get("backtest_filter", {})
    return cfg.get(market, {})


def pump_expr(cfg: dict[str, Any], per_day: int = 1) -> str:
    """True on a bar in a pump or its dump: price at least 2x its lowest low of `double_in` sessions at any time in the
    last `remember` sessions, or `big_days` sessions up `big_day_pct`% or more within 10 sessions."""
    p = cfg.get("pump", {})
    d, keep = int(p.get("double_in", 20)) * per_day, int(p.get("remember", 20)) * per_day
    days, pct = int(p.get("big_days", 3)), float(p.get("big_day_pct", 15)) / 100
    return (f"(highest(close / lowest(low, {d}) >= 2, {keep}) > 0 or "
            f"sma(close / prev(close, {per_day}) - 1 >= {pct:g}, {10 * per_day}) * 10 >= {days})")


def filter_rules(market: str, per_day: int = 1) -> list[str]:
    """Extra entry rules for one stock's copy of a spec (`per_day` = bars per session: 1 daily, about 7 hourly)."""
    cfg = config(market)
    out = []
    if cfg.get("min_price") is not None:
        out.append(f"close >= {float(cfg['min_price']):g}")
    if cfg.get("min_value_20d") is not None:  # average value traded per session over 20 sessions
        out.append(f"sma(close * volume, {20 * per_day}) * {per_day} >= {float(cfg['min_value_20d']):g}")
    if cfg.get("no_zero_volume_days"):
        # A session with no volume, not a bar: Yahoo's 09:00 IDX hourly bar has no volume on about 95% of days (vault:
        # IDX), so a per-bar test refused nearly every hourly entry and intraday batches reported "never fired".
        vol = "volume" if per_day == 1 else f"sma(volume, {per_day})"
        out.append(f"lowest({vol}, {int(cfg['no_zero_volume_days']) * per_day}) > 0")
    if cfg.get("pump"):
        out.append(f"not {pump_expr(cfg, per_day)}")
    return out


def reviewed(market: str = "idx") -> dict[str, dict[str, Any]]:
    """Stocks the pump reviewer judged manipulated: {symbol: {reason, source, reviewed}}. Empty when not run yet."""
    try:
        data = json.loads(REVIEW.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    out = {}
    for r in data.get("stocks", []) if isinstance(data, dict) else []:
        sym = str(r.get("symbol", "")).upper()
        if r.get("verdict") == "manipulated" and sym.startswith("IDX:" if market == "idx" else "NASDAQ:"):
            out[sym] = {"reason": str(r.get("reason", ""))[:200], "source": r.get("source"),
                        "reviewed": data.get("reviewed")}
    return out


def scan(days: int = 120, top: int = 30, panel: pd.DataFrame | None = None) -> list[dict[str, Any]]:
    """No AI: the IDX stocks the pump rule flags most over the last `days` sessions, from the IDX Brief's cached daily
    bars. Writes data/cache/pump_candidates.json for the pump reviewer and returns the rows."""
    if panel is None:
        panel = pd.read_parquet(PANEL)
    df = panel.reset_index()
    df.columns = [str(c).lower() for c in df.columns]
    tick = next(c for c in df.columns if c not in ("date", "open", "high", "low", "close", "volume"))
    p = config("idx").get("pump", {})
    d, keep = int(p.get("double_in", 20)), int(p.get("remember", 20))
    days_n, pct = int(p.get("big_days", 3)), float(p.get("big_day_pct", 15)) / 100
    rows = []
    for t, g in df.sort_values([tick, "date"]).groupby(tick):
        g = g.set_index("date").dropna(subset=["high", "low", "close"])  # the cache has rows a stock did not trade
        if len(g) < d + 10:
            continue
        doubled = (g["close"] / g["low"].rolling(d).min() >= 2).astype(float).rolling(keep).max() > 0
        big = (g["close"].pct_change() >= pct).astype(float).rolling(10).sum() >= days_n
        flag = (doubled | big).tail(days)
        if not flag.any():
            continue
        last = g.tail(days)
        rows.append({"symbol": f"IDX:{str(t).removesuffix('.JK')}", "flag_days": int(flag.sum()),
                     "max_runup_pct": round(100 * float((last["close"] / last["low"].rolling(d, min_periods=1).min()).max() - 1), 1),
                     "big_up_days": int((last["close"].pct_change() >= pct).sum()),
                     # a daily move past IDX's 35% price limit: a split, rights issue or bad tick in these unadjusted
                     # bars, not trading; the reviewer must check it before calling the stock a pump
                     "limit_breaks": int((last["close"].pct_change().abs() > 0.35).sum()),
                     "drop_from_high_pct": round(100 * float(last["close"].iloc[-1] / last["high"].max() - 1), 1),
                     "last_close": float(last["close"].iloc[-1]),
                     "value_20d": round(float((last["close"] * last["volume"]).tail(20).mean()), 0),
                     "last_date": str(pd.Timestamp(last.index[-1]).date())})
    rows.sort(key=lambda r: (-r["flag_days"], -r["max_runup_pct"]))
    rows = rows[:top]
    CANDIDATES.parent.mkdir(parents=True, exist_ok=True)
    CANDIDATES.write_text(json.dumps(sanitize({"made": datetime.now(UTC).isoformat(timespec="seconds"), "days": days,
                                      "rule": pump_expr(config("idx")), "stocks": rows}), indent=1, allow_nan=False),
                          encoding="utf-8")
    return rows
