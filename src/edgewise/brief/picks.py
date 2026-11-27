"""Brief picks: a pick exists only when a graded strategy fired on that stock's last closed bar.

    strategies(min_grade)   every live IDX strategy with its grade and whether it may feed the picks
    ladder(...)             TP1..TP3 for one plan, spread apart; the last is the full exit
    build(ctx, i, r)        the picks of session `i`: at most `show_max` per kind, none when nothing qualifies

Rules (config/brief.yaml -> picks): a strategy feeds the picks only at grade `min_grade` (D since 2026-11-26, was C) or better on real data
(src/edgewise/backtest/grade.py). There is no minimum number of picks. A strategy feeds the list its YAML `kind:` names
(intraday, swing or bagger; without one: swing on daily bars, intraday below). Entry is the next open; stop, targets and holding time are the strategy's own
exit rules; the size comes from portfolio.risk.plan (config/risk.yaml limits). Signals use bars up to session `i`
only, so a past day can be replayed with the same code. Paper only: nothing here places an order.
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np
import pandas as pd
import yaml

from edgewise.brief import signals
from edgewise.data.market import ROOT
from edgewise.strategies.spec import trade_kind

GRADES = "ABCDF"  # best first; there is no E
SWING_TFS = ("1d", "1w")
PICK_KINDS = ("intraday", "swing", "bagger")  # one pick list each, from the strategy YAML's `kind:`
MIN_BARS = 60  # a stock needs this many bars before a strategy is asked about it


def grade_ok(grade: str | None, floor: str) -> bool:
    return bool(grade) and grade in GRADES and floor in GRADES and GRADES.index(grade) <= GRADES.index(floor)


def strategies(min_grade: str, grades: list[dict[str, Any]] | None = None) -> list[dict[str, Any]]:
    """Live IDX strategies (not idea, rejected or retired), best grade first, each with the evidence behind its grade."""
    from edgewise.backtest import grade as grademod
    from edgewise.screener import hunt

    grades = grademod.strategy_grades() if grades is None else grades
    out = []
    for s in hunt.strategies_for("idx", grades):
        g = s["grade_info"]
        best = g["results"][0] if g and g.get("results") else {}
        out.append({
            "spec": s["spec"], "name": s["name"], "tf": s["tf"],
            "kind": trade_kind(yaml.safe_load((ROOT / s["spec"]).read_text(encoding="utf-8")) or {}, s["tf"]),
            "grade": g["grade"] if g else None, "score": g["score"] if g else None,
            "eligible": bool(g) and grade_ok(g["grade"], min_grade),
            "tested_on": best.get("symbol"), "oos_trades": best.get("trades"),
            "oos_expectancy_r": best.get("expectancy_r"), "oos_profit_factor": best.get("profit_factor"),
            "why": "; ".join((best.get("reasons") or [])[:2]) if g else
            "No gradeable test yet: run it on LQ45 or All IDX in the Strategy Tester.",
        })
    return sorted(out, key=lambda s: (GRADES.index(s["grade"]) if s["grade"] else len(GRADES),
                                      -(s["score"] or 0), s["name"]))


def _floor_tick(x: float, bands: list[dict[str, Any]]) -> float:
    tk = float(signals.tick(x, bands))
    return math.floor(round(x / tk, 9)) * tk


def ladder(entry: float, stop_dist: float, final_dist: float, lots: int | None, bands: list[dict[str, Any]],
           tc: dict[str, Any]) -> list[dict[str, Any]]:
    """Take-profit levels up to the strategy's own target, evenly spaced. The count grows with the size of the move
    so the levels sit about `min_gap_pct` of the entry or more apart: a +12% target stays one level, +18% becomes two
    (+9%, +18%), +30% three. Never more than `max`, never more levels than lots, and the last level sells
    everything left. The gap is a guide: a +60% target still gets three levels, 20% apart."""
    gain = 100 * final_dist / entry
    n = int(min(int(tc["max"]), max(1, gain // float(tc["min_gap_pct"]))))
    if lots is not None:
        n = max(1, min(n, int(lots)))
    out: list[dict[str, Any]] = []
    left, last = lots, entry
    for k in range(1, n + 1):
        price = _floor_tick(entry + final_dist * k / n, bands)
        if price <= last:  # two levels landed on one tick (tiny targets on a coarse grid): keep them apart
            price = last + float(signals.tick(last, bands))
        last = price
        part = None if lots is None else (int(lots) // n if k < n else left)
        if part is not None and left is not None:
            left -= part
        out.append({"label": f"TP{k}", "price": price, "gain_pct": 100 * (price / entry - 1),
                    "r": (price - entry) / stop_dist, "lots": part,
                    "share": (part / lots) if lots else 1 / n, "full_exit": k == n})
    return out


def _frame(ctx: Any, i: int, ticker: str, tf: str) -> pd.DataFrame | None:
    """Bars a strategy may see for the brief of session `i`: daily bars up to `i`, or 1-hour bars closed by the
    brief's decision time on that day (fetched only when an intraday strategy is eligible)."""
    if tf in SWING_TFS:
        b = ctx.bars(ticker, i)
        df = pd.DataFrame({k: b[k][: i + 1] for k in ("open", "high", "low", "close", "volume")}, index=ctx.dates[: i + 1])
        return df[np.isfinite(df["close"])]
    from edgewise.brief import data
    from edgewise.data.market import DataError, load_ohlcv

    try:
        df = load_ohlcv(f"IDX:{ticker}", tf)
    except (DataError, ValueError, OSError):
        return None
    cut = data.decision_time(ctx.dates[i:i + 1], ctx.cfg["decision_time"])[0]
    idx = df.index if df.index.tz is not None else df.index.tz_localize("UTC")
    return df[idx + pd.Timedelta(tf) <= cut]


def _hold(kind: str, max_days: int, exit_when: str | None) -> str:
    if kind == "intraday":
        return "Same session: in at the open, out by the close (about 7 hours)."
    return (f"Up to {max_days} sessions" + (f", or earlier when the strategy's exit rule fires ({exit_when})."
                                            if exit_when else "."))


def one(ctx: Any, i: int, ticker: str, strat: dict[str, Any], sig: dict[str, Any], row: pd.Series) -> dict[str, Any]:
    """A full plan for one fired signal: entry, stop, the TP ladder, size, holding time, thesis and the case against."""
    from edgewise.portfolio import risk as riskmod
    from edgewise.strategies.spec import load_spec

    kind, pc, tc = strat["kind"], ctx.cfg["picks"][strat["kind"]], ctx.cfg["picks"]["targets"]
    bands = ctx.idx_cfg["tick_size_bands"]
    spec = load_spec(ROOT / strat["spec"])
    close = float(ctx.raw_close(i)[ticker])
    tk = float(signals.tick(close, bands))
    stop_d = max(tk, round(float(sig["stop_dist"]) / tk) * tk)
    own = sig.get("target_dist")
    # a strategy with no fixed target (it exits on a rule) gets the larger of 3R and Rassam's minimum gain for the kind
    final_d = float(own) if own and math.isfinite(own) else max(3 * stop_d, close * float(pc["min_gain_pct"]) / 100)
    final_d = max(tk, math.ceil(round(final_d / tk, 9)) * tk)
    tps = ladder(close, stop_d, final_d, None, bands, tc)
    blended = sum(t["price"] for t in tps) / len(tps)  # equal parts at each level: the average exit if all are reached
    try:
        sized = riskmod.plan(f"IDX:{ticker}", "long", close, close - stop_d, [blended], float(ctx.cfg["paper_equity_idr"]))
    except ValueError as e:
        sized = {"ok": False, "checks": [{"id": "plan", "label": str(e), "pass": False}]}
    lots = sized.get("lots")
    if lots:
        tps = ladder(close, stop_d, final_d, int(lots), bands, tc)
    try:
        cap = int(float(spec.exit.get("time_stop_bars") or 0))
    except (TypeError, ValueError):
        cap = 0
    max_days = 1 if kind == "intraday" else (cap or int(pc["max_days"]))
    exit_when = spec.exit.get("exit_when")
    stop = close - stop_d
    return {
        "symbol": f"IDX:{ticker}", "ticker": ticker, "name": ctx.names.get(ticker, ""), "kind": kind,
        "strategy": {k: strat[k] for k in ("spec", "name", "tf", "grade", "score", "tested_on", "oos_trades",
                                           "oos_expectancy_r", "oos_profit_factor")},
        "confluence": sig.get("confluence"),
        "plan": {"kind": kind, "ref": close, "entry": close, "atr": float(ctx.f["atrp"][ticker].iloc[i]) * close,
                 "tick": tk, "stop": stop, "stop_dist": stop_d, "target": close + final_d, "target_dist": final_d,
                 "targets": tps, "rr": final_d / stop_d, "rr_blended": (blended - close) / stop_d,
                 "max_days": max_days, "target_from": ("the strategy's own target" if own and math.isfinite(own) else
                                                       "3R or the minimum gain, whichever is larger (the strategy has no fixed target)")},
        "hold": _hold(kind, max_days, exit_when), "lots": lots, "position_value": sized.get("position_value"),
        "loss_at_stop": sized.get("loss_at_stop"), "risk_ok": bool(sized.get("ok")),
        "risk_checks": [{"label": c["label"], "pass": c["pass"]} for c in sized.get("checks", [])],
        "tier": str(row["tier"]), "flow_label": str(row["label"]),
        "thesis": (f"{strat['name']} (grade {strat['grade']}) fired on this close. "
                   + " ".join(str(spec.raw.get("summary") or "").split())).strip(),
        "invalidation": (f"A fill below {_px(stop)} (the strategy's stop), an open at or below the stop, or no target "
                         f"within {max_days} session{'s' if max_days != 1 else ''}."),
        "against": (f"The strategy's grade is {strat['grade']}, not proof of an edge: {strat['why'] or 'see its test'}. "
                    "One gap through the stop loses more than planned, and the grade comes from a pooled test, "
                    "not from this stock alone."),
    }


def _px(v: float) -> str:
    return f"{v:,.0f}" if float(v).is_integer() else f"{v:,.2f}"


def build(ctx: Any, i: int, r: pd.DataFrame, strats: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    """Picks for session `i`. `r` is that day's frame of liquid stocks (build.day_frame)."""
    from edgewise.screener import hunt

    pcfg = ctx.cfg["picks"]
    floor = str(pcfg.get("min_grade", "C"))
    strats = strategies(floor) if strats is None else strats
    found: dict[str, dict[str, dict[str, Any]]] = {k: {} for k in PICK_KINDS}
    skipped = 0
    for s in (x for x in strats if x["eligible"]):  # best grade first: a stock keeps its best strategy's plan
        pc = pcfg[s["kind"]]
        ok = r[(r["value20"] >= float(pc["min_value"])) & (r["close"] >= float(pc["min_price"]))]
        for t in ok.index:
            if t in found[s["kind"]]:
                continue
            df = _frame(ctx, i, t, s["tf"])
            if df is None or len(df) < MIN_BARS:
                continue
            try:
                sig = hunt.strategy_signal(s["spec"], df, "long", 1)
            except (ValueError, KeyError, ArithmeticError):
                skipped += 1  # the strategy's rules cannot run on this stock's bars (too short for an indicator)
                continue
            if sig:
                found[s["kind"]][t] = one(ctx, i, t, s, sig, r.loc[t])
    out: dict[str, Any] = {}
    for kind in PICK_KINDS:
        rows = sorted(found[kind].values(), key=lambda p: (
            GRADES.index(p["strategy"]["grade"]), -(p["strategy"]["score"] or 0), -(p["confluence"] or 0),
            -float(r.loc[p["ticker"], "value20"])))
        out[kind] = rows[: int(pcfg[kind]["show_max"])]
    live = [s for s in strats if s["eligible"]]
    best = next((s for s in strats if s["grade"]), None)
    if live:
        note = (f"{len(live)} IDX strateg{'y is' if len(live) == 1 else 'ies are'} graded {floor} or better and "
                f"scanned the liquid stocks: {len(out['intraday'])} intraday, {len(out['swing'])} swing and "
                f"{len(out['bagger'])} bagger setups fired.")
    elif best:
        note = (f"No picks: no IDX strategy is graded {floor} or better on real data. The best is {best['name']} at "
                f"grade {best['grade']} ({best['why']}).")
    else:
        note = f"No picks: no IDX strategy has a grade yet. A pick needs a strategy graded {floor} or better."
    return {**out, "min_grade": floor, "strategies": strats, "note": note, "skipped": skipped}
