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

3. **Crypto movers** (`crypto_movers`, 2026-11-28): the fastest USDT perps now, from the screener's cached table, with
   a stage and the side the event study supports (vault: "2026-11-28 Crypto pump and dump study").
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


# ── crypto movers (no AI): the perps moving fastest right now, staged by the 2026-11-28 event study ──
# Stages put the study's events (scripts/research/crypto_pump_study.py) on the live screener table's fields:
#   dumping   chg_1h <= -10% on rvol_1h >= 5 (study event DROP1), or a coin up 30%+ in 24 h now down 5%+ in the hour
#   early     chg_1h >= +10% on rvol_1h >= 5 (study event SPIKE1) and under +30% in 24 h
#   extended  chg_24h >= +30% (study event PUMP24's price leg; the table has no 7-day volume baseline to test its 3x)
#   quiet     none of these
STUDY_NOTE = "2026-11-28 Crypto pump and dump study"
MOVERS_CANDIDATES = ROOT / "data" / "cache" / "pump_candidates_crypto.json"
MIN_VALUE_24H = 1e6  # the study's floor: under $1M a day the fills it priced are not credible
# The side the study supports per stage, or None. Only cells that held in sample AND out of sample may set one; on
# 2026-11-28 none did (27 cells, looks 1 and 2 in the study note), so every bias is None.
STAGE_BIAS: dict[str, str | None] = {"early": None, "extended": None, "dumping": None}
STAGE_EVIDENCE: dict[str, str] = {  # what the study measured for the stage, net per trade, quoted in `why`
    "early": "shorting the next open made +1.5% over 24 h in sample but +0.2% out of sample, riding it lost",
    "extended": "shorting the next open made +1.4% over 24 h in sample but +0.7% out of sample, riding it lost",
    "dumping": "neither the rebound long nor the continuation short held",
}


def _stage(chg_1h: float, rvol: float, chg_24h: float | None) -> str:
    up_day = chg_24h is not None and chg_24h >= 30
    if (chg_1h <= -10 and rvol >= 5) or (up_day and chg_1h <= -5):
        return "dumping"
    if chg_1h >= 10 and rvol >= 5 and not up_day:
        return "early"
    return "extended" if up_day else "quiet"


def _why(stage: str, chg_1h: float, rvol: float, chg_24h: float | None) -> str:
    day = "" if chg_24h is None else f", {chg_24h:+.0f}% in 24 h"
    move = f"{chg_1h:+.1f}% in the last hour on {rvol:.1f}x volume{day}"
    if stage == "quiet":
        return f"{move[0].upper()}{move[1:]}: no pump or dump stage."
    bias, ev = STAGE_BIAS.get(stage), STAGE_EVIDENCE.get(stage, STUDY_NOTE)
    if bias is None:
        return f"{move[0].upper()}{move[1:]}: {stage}; stand aside, no side held out of sample in the study ({ev})."
    return f"{move[0].upper()}{move[1:]}: {stage}; {bias} per the study ({ev})."


def crypto_movers(venue: str = "binance", top: int = 30) -> dict[str, Any]:
    """The fastest-moving USDT perps now, ranked by |chg_1h| x rvol_1h, with a stage and the side the event study
    supports. Built on the screener's cached table (screener/crypto.py): no new requests, no AI."""
    from edgewise.screener import crypto

    t = crypto.table(venue)
    rows = []
    for r in t.get("rows", []):
        chg, rvol, value = r.get("chg_1h"), r.get("rvol_1h"), r.get("vol_1d")
        if chg is None or rvol is None or r.get("last") is None or not value or value < MIN_VALUE_24H:
            continue
        stage = _stage(chg, rvol, r.get("chg_1d"))
        rows.append({"symbol": str(r["symbol"]).removesuffix(".P"), "venues": r.get("venues"), "price": r["last"],
                     "chg_1h": chg,
                     "chg_24h": r.get("chg_1d"), "rvol_1h": rvol, "vlt_1h": r.get("vlt_1h"),
                     "funding_h": r.get("funding_h"), "oi_chg_1h": r.get("oi_chg_1h"), "value_24h": value,
                     "stage": stage, "bias": STAGE_BIAS.get(stage), "why": _why(stage, chg, rvol, r.get("chg_1d")),
                     "_speed": abs(chg) * rvol})
    rows.sort(key=lambda x: -x["_speed"])
    for x in rows:
        del x["_speed"]
    return {"as_of": t.get("as_of") or datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"), "venue": venue,
            "rows": rows[:top],
            "rules": ("Ranked by |1h change| x 1h relative volume, coins under $1M a day left out; dumping = down 10%+ "
                      "in the hour on 5x volume or a 30%+ day coin falling 5%+ in the hour, early = up 10%+ in the hour "
                      "on 5x volume and under 30% on the day, extended = up 30%+ on the day; bias only where the "
                      f"event study ({STUDY_NOTE}) held in and out of sample, which no stage did.")}
