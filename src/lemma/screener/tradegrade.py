"""One trade's grade (A to F) and risk level, for the Screener popup and the IDX Brief picks. Pure: no I/O, no AI.

    grade_trade(plan, strategy_grade, rules_met_share, chart_flags) -> {grade, score, risk, risk_points, rr, why}

`plan`: entry, stop, targets (prices, nearest first), atr_pct (ATR as % of price), value_traded (a day, in the
market's currency), market ("idx", "us" or "crypto"); optional side ("long"/"short", read from stop vs entry when
missing) and pump (True when the pump rule flags the symbol).

Grade = how good this trade is if taken, from four parts (points out of 100):
- the strategy's backtest grade (STRATEGY_POINTS, 30): a trade cannot be better than the evidence behind its setup;
- the share of the strategy's entry rules and confluences that hold now (30, full at 100%, none under MIN_SHARE);
- the chart confirmations that agree (20: trend, structure, volume, level, relative strength, volatility);
- reward to risk to the last target (20, full at RR_FULL).
Letters at GRADE_CUTS. The trade grade is capped one letter above the strategy's grade (a C strategy gives at most a B
trade) and at D without a graded strategy.

Risk = what can go wrong in money, from points (RISK_LEVELS): stop distance (STOP_PCT), daily volatility (ATR_PCT),
liquidity (LIQUIDITY, per market), a weak or missing strategy grade, and the pump flag. The thresholds are set by
reasoning, not fitted: they rank trades, they do not predict them.
"""

from __future__ import annotations

from typing import Any

GRADES = "ABCDF"
STRATEGY_POINTS = {"A": 30, "B": 26, "C": 20, "D": 10, "F": 0}
MIN_SHARE = 0.5          # under half of a strategy's conditions met: no points for alignment
RR_FULL = 3.0            # reward:risk at which the R:R part is full; 1:1 or worse gives nothing
GRADE_CUTS = ((80, "A"), (65, "B"), (50, "C"), (35, "D"))   # else F
# risk points: (threshold, points) pairs checked from the largest
STOP_PCT = ((15.0, 3), (8.0, 2), (4.0, 1))        # stop distance, % of entry
ATR_PCT = ((8.0, 2), (4.0, 1))                     # ATR(14) of the trade's bars, % of price
LIQUIDITY = {                                      # value traded a day: under the first is 2 points, under the second 1
    "idx": (5e9, 20e9),       # Rp
    "us": (20e6, 100e6),      # USD
    "crypto": (5e6, 50e6),    # USDT
}
RISK_LEVELS = ((6, "very high"), (4, "high"), (2, "medium"))   # else low
# Crypto screeners (Rassam, 2026-11-29): 1R is the floor and always avoided, 2R the minimum position, swings want 3R
# (2R only when the strategy's full entry fired, not on a near-miss).
CRYPTO_RR_FLOOR, CRYPTO_RR_MIN, CRYPTO_RR_SWING = 1.0, 2.0, 3.0


def _ramp(x: float, lo: float, hi: float) -> float:
    return min(1.0, max(0.0, (x - lo) / (hi - lo)))


def _points(x: float, table: tuple[tuple[float, int], ...]) -> int:
    return next((p for t, p in table if x >= t), 0)


def reward_risk(plan: dict[str, Any]) -> float | None:
    """Reward to risk from the entry to the last target. None without a usable stop or target."""
    entry, stop, tgts = plan.get("entry"), plan.get("stop"), [t for t in plan.get("targets") or [] if t]
    if not entry or not stop or not tgts or entry == stop:
        return None
    risk = abs(entry - stop)
    return round(abs(tgts[-1] - entry) / risk, 2)


def crypto_rr(rr: float | None, kind: str, fired: bool, trails: bool,
              backed: dict[str, Any] | None = None) -> tuple[str, str | None]:
    """The crypto R:R rule for one setup: ("drop" | "avoid" | "ok", reason). "drop" is never listed, "avoid" is
    capped at D (alerts need C). A strategy that trails its exit has no fixed target: it is judged at the furthest R
    its own backtest trades support (`backed`, from backtest/timing.py backed_level), not at the 2R reference line."""
    seen = ""
    if trails:
        if backed is None:
            return "avoid", "capped at D: the strategy trails its exit and has too few timed backtest trades to judge its R:R"
        rr = float(backed["level_r"])
        seen = (f"trailing exit judged at {rr:g}R from {backed['n']} backtest trades ("
                + ", ".join(f"{x['r']}R reached by {x['hits']}, {x['hit_pct']:g}% vs {x['need_pct']:g}% break-even"
                            for x in backed["levels"]) + ")")
    if rr is None or rr < CRYPTO_RR_FLOOR:
        return "drop", seen or None
    cap = None
    if rr < CRYPTO_RR_MIN:
        cap = f"capped at D: {rr:g}R is under the {CRYPTO_RR_MIN:g}R minimum for a crypto position"
    elif kind == "swing" and rr < CRYPTO_RR_SWING and not fired:
        cap = (f"capped at D: a {rr:g}R swing passes only when the full entry fired; "
               f"a near-miss swing needs {CRYPTO_RR_SWING:g}R")
    return "avoid" if cap else "ok", "; ".join(x for x in (cap, seen) if x) or None


def grade_trade(plan: dict[str, Any], strategy_grade: str | None, rules_met_share: float | None,
                chart_flags: dict[str, bool] | None) -> dict[str, Any]:
    why: list[str] = []
    sg = strategy_grade if strategy_grade in STRATEGY_POINTS else None
    share = max(0.0, min(1.0, float(rules_met_share or 0.0)))
    flags = chart_flags or {}
    rr = reward_risk(plan)

    p_strat = STRATEGY_POINTS[sg] if sg else 0
    p_share = 30 * _ramp(share, MIN_SHARE, 1.0)
    agree = sum(bool(v) for v in flags.values())
    p_chart = 20 * agree / len(flags) if flags else 0.0
    p_rr = 20 * _ramp(rr, 1.0, RR_FULL) if rr is not None else 0.0
    score = round(p_strat + p_share + p_chart + p_rr, 1)
    grade = next((g for cut, g in GRADE_CUTS if score >= cut), "F")
    why.append(f"strategy grade {sg or 'none'} ({p_strat:g}/30), {share:.0%} of its conditions met ({p_share:.0f}/30), "
               f"{agree} of {len(flags)} chart checks agree ({p_chart:.0f}/20), "
               f"reward:risk {rr if rr is not None else 'n/a'} ({p_rr:.0f}/20)")
    cap = "D" if not sg else GRADES[max(0, GRADES.index(sg) - 1)]
    if GRADES.index(grade) < GRADES.index(cap):
        why.append(f"capped at {cap}: a trade is graded at most one letter above its strategy's backtest grade"
                   if sg else "capped at D: no graded strategy backs it")
        grade = cap

    entry, stop = float(plan.get("entry") or 0), float(plan.get("stop") or 0)
    stop_pct = abs(entry - stop) / entry * 100 if entry and stop else None
    atr = plan.get("atr_pct")
    lo, mid = LIQUIDITY.get(str(plan.get("market") or "idx"), LIQUIDITY["idx"])
    value = plan.get("value_traded")
    pts = {"stop": _points(stop_pct, STOP_PCT) if stop_pct is not None else 2,
           "volatility": _points(float(atr), ATR_PCT) if atr is not None else 1,
           "liquidity": (2 if value < lo else 1 if value < mid else 0) if value is not None else 2,
           "strategy": 0 if sg in ("A", "B", "C") else 1 if sg == "D" else 2,
           "pump": 2 if plan.get("pump") else 0}
    total = sum(pts.values())
    risk = next((lvl for cut, lvl in RISK_LEVELS if total >= cut), "low")
    bits = [f"stop {stop_pct:.1f}% away" if stop_pct is not None else "no stop",
            f"ATR {float(atr):.1f}%" if atr is not None else "ATR unknown",
            "thin liquidity" if pts["liquidity"] == 2 else "modest liquidity" if pts["liquidity"] == 1 else "liquid"]
    if pts["strategy"]:
        bits.append(f"strategy grade {sg or 'none'}")
    if pts["pump"]:
        bits.append("pump flagged")
    why.append(f"{risk} risk: " + ", ".join(bits))
    return {"grade": grade, "score": score, "risk": risk, "risk_points": total, "rr": rr, "why": why}
