"""How long a strategy's trades took to reach a profit level, measured on its own backtest trades.

Each batch trade records `to_r`: the first bar its best price reached 1, 2, 3, 4, 5, 6, 8 and 10 R (engine.R_LEVELS).
`days_to_target` answers, for a target `r` R away: how often the strategy's trades got there, and in how many
sessions (median and middle half) when they did. A target between two recorded levels uses the next level up, so the
estimate leans slow and rare rather than fast and sure. Hourly bars are turned into sessions at 7 bars a session (IDX).
"""

from __future__ import annotations

import statistics
from typing import Any

from edgewise.backtest.engine import R_LEVELS

BARS_PER_SESSION = {"1d": 1, "1h": 7}
MIN_TRADES = 20  # fewer trades with timing data than this: no estimate
MIN_HITS = 10    # fewer trades than this reached a level: its hit rate is too thin to back the level


def level_for(r: float) -> int | None:
    """The recorded R level used for a target `r` R away: the smallest one at or above it."""
    return next((k for k in R_LEVELS if k >= r - 1e-9), None)


def days_to_target(trades: list[dict[str, Any]], r: float, tf: str = "1d") -> dict[str, Any] | None:
    """{level_r, hit_pct, median_days, p25_days, p75_days, n} from a strategy's trades, or None when too few trades
    carry timing data (batches saved before 2026-11-28 do not) or the target is beyond 10R."""
    k = level_for(r)
    timed = [t for t in trades if isinstance(t.get("to_r"), dict)]
    if k is None or len(timed) < MIN_TRADES:
        return None
    per = BARS_PER_SESSION.get(tf, 1)
    bars = sorted(t["to_r"][str(k)] for t in timed if str(k) in t["to_r"])
    out: dict[str, Any] = {"level_r": k, "n": len(timed), "hit_pct": round(100 * len(bars) / len(timed), 1),
                           "median_days": None, "p25_days": None, "p75_days": None}
    if bars:
        q = statistics.quantiles(bars, n=4) if len(bars) >= 2 else [bars[0]] * 3
        out |= {"median_days": round(statistics.median(bars) / per, 1), "p25_days": round(q[0] / per, 1),
                "p75_days": round(q[2] / per, 1)}
    return out


def backed_level(trades: list[dict[str, Any]], levels: tuple[int, ...] = (1, 2, 3)) -> dict[str, Any] | None:
    """The furthest R level a strategy's own trades support: {level_r (0 = none), n, levels: [{r, hits, hit_pct,
    need_pct, ok}]}, or None with under MIN_TRADES timed trades. For a strategy that trails its exit, so has no target.

    A level is backed when at least MIN_HITS trades reached it and the hit rate is at or above break-even for taking
    profit there: L / (R + L), where L is the average loss of the trades that did not reach it (a trailing exit often
    loses less than 1R). Misses are net of costs; a hit counts as the full R, before its exit costs."""
    timed = [t for t in trades if isinstance(t.get("to_r"), dict) and isinstance(t.get("r"), (int, float))]
    if len(timed) < MIN_TRADES:
        return None
    rows = []
    for k in levels:
        missed = [t["r"] for t in timed if str(k) not in t["to_r"]]
        hits = len(timed) - len(missed)
        loss = max(0.0, -statistics.fmean(missed)) if missed else 0.0
        hit, need = 100 * hits / len(timed), 100 * loss / (k + loss)
        rows.append({"r": k, "hits": hits, "hit_pct": round(hit, 1), "need_pct": round(need, 1),
                     "ok": hits >= MIN_HITS and hit >= need})
    return {"level_r": max((x["r"] for x in rows if x["ok"]), default=0), "n": len(timed), "levels": rows}
