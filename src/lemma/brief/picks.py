"""Brief picks. The newest brief shows the Screener's own IDX scan (`screened`, D-113): every stock it lists, each with
its chart and analysis, `fired` or still setting up. A past day is replayed with `build`: graded strategies that fired.

    strategies(min_grade)   every live IDX strategy with its grade and whether it may feed the picks
    ladder(...)             TP1..TP3 for one plan, spread apart; the last is the full exit
    build(ctx, i, r)        the picks of session `i`: at most `show_max` per kind, none when nothing qualifies

Rules (config/brief.yaml -> picks): a strategy feeds the picks only at grade `min_grade` (D since 2026-11-26, was C) or better on real data
(src/lemma/backtest/grade.py). There is no minimum number of picks. A strategy feeds the list its YAML `kind:` names
(intraday, swing or bagger; without one: swing on daily bars, intraday below). Entry is the next open; stop, targets and holding time are the strategy's own
exit rules; the size comes from portfolio.risk.plan (config/risk.yaml limits). Signals use bars up to session `i`
only, so a past day can be replayed with the same code. Paper only: nothing here places an order.
"""

from __future__ import annotations

import math
import re
from typing import Any

import numpy as np
import pandas as pd
import yaml

from lemma.brief import signals
from lemma.data.market import ROOT
from lemma.strategies.spec import manage_text, trade_kind

GRADES = "ABCDF"  # best first; there is no E
SWING_TFS = ("1d", "1w")
PICK_KINDS = ("intraday", "swing", "bagger")  # one pick list each, from the strategy YAML's `kind:`
MIN_BARS = 60  # a stock needs this many bars before a strategy is asked about it
BREADTH_RULE = re.compile(r"breadth\((\d+)\)\s*>=?\s*(\d*\.?\d+)")  # the market-wide rule: window, level


def grade_ok(grade: str | None, floor: str) -> bool:
    return bool(grade) and grade in GRADES and floor in GRADES and GRADES.index(grade) <= GRADES.index(floor)


def strategies(min_grade: str, grades: list[dict[str, Any]] | None = None) -> list[dict[str, Any]]:
    """Live IDX strategies (not idea, rejected or retired), best grade first, each with the evidence behind its grade."""
    from lemma.backtest import grade as grademod
    from lemma.screener import hunt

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
            "tested_on": best.get("symbol"), "oos_trades": best.get("trades"), "result_id": best.get("id"),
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


def managed_ladder(entry: float, stop_dist: float, final_dist: float, lots: int | None, bands: list[dict[str, Any]],
                   partials: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The strategy's own partial take-profits (exit.manage.partials: at_r, pct of the position), then the rest at the
    final target. Lots are rounded down per level; the last level sells everything left."""
    levels = [(float(x["at_r"]) * stop_dist, float(x["pct"]) / 100) for x in sorted(partials, key=lambda x: x["at_r"])
              if float(x["at_r"]) * stop_dist < final_dist]
    levels.append((final_dist, max(0.0, 1 - sum(f for _, f in levels))))
    out: list[dict[str, Any]] = []
    left, last = lots, entry
    for k, (dist, frac) in enumerate(levels, 1):
        price = max(_floor_tick(entry + dist, bands), last + float(signals.tick(last, bands)))
        last = price
        full = k == len(levels)
        part = None if lots is None else (left if full else min(left, int(lots * frac)))
        if part is not None:
            left -= part
        out.append({"label": f"TP{k}", "price": price, "gain_pct": 100 * (price / entry - 1),
                    "r": (price - entry) / stop_dist, "lots": part, "share": (part / lots) if lots else frac,
                    "full_exit": full})
    return out


def _trades_of(strat: dict[str, Any]) -> list[dict[str, Any]]:
    """The strategy's graded batch trades, for timing (cached on the strategy row)."""
    if "_trades" not in strat:
        from lemma.backtest.batch import get_trades
        strat["_trades"] = (get_trades(str(strat.get("result_id") or "")) or {}).get("trades") or []
    return strat["_trades"]


def _frame(ctx: Any, i: int, ticker: str, tf: str,
           fetched: dict[tuple[str, str], pd.DataFrame | None] | None = None) -> pd.DataFrame | None:
    """Bars a strategy may see for the brief of session `i`: daily bars up to `i`, or 1-hour bars closed by the
    brief's decision time on that day (fetched only when an intraday strategy is eligible). `fetched` keeps each
    stock's download for the next strategy on the same timeframe: one Yahoo call a stock, not one a strategy."""
    if tf in SWING_TFS:
        b = ctx.bars(ticker, i)
        df = pd.DataFrame({k: b[k][: i + 1] for k in ("open", "high", "low", "close", "volume")}, index=ctx.dates[: i + 1])
        df = df[np.isfinite(df["close"])]
        df.attrs["symbol"] = f"IDX:{ticker}"  # like data.market.load_ohlcv: per-stock rules (foreign_net) look it up
        return df
    from lemma.brief import data
    from lemma.data.market import DataError, load_ohlcv

    if fetched is None or (ticker, tf) not in fetched:
        try:
            got = load_ohlcv(f"IDX:{ticker}", tf)
        except (DataError, ValueError, OSError):
            got = None  # kept too: a stock Yahoo refused is not asked again by every strategy
        if fetched is not None:
            fetched[(ticker, tf)] = got
    else:
        got = fetched[(ticker, tf)]
    if got is None:
        return None
    df = got
    cut = data.decision_time(ctx.dates[i:i + 1], ctx.cfg["decision_time"])[0]
    idx = df.index if df.index.tz is not None else df.index.tz_localize("UTC")
    return df[idx + pd.Timedelta(tf) <= cut]


def _hold(kind: str, max_days: int, exit_when: str | None) -> str:
    if kind == "intraday":
        return "Same session: in at the open, out by the close (about 7 hours)."
    return (f"Up to {max_days} sessions" + (f", or earlier when the strategy's exit rule fires ({exit_when})."
                                            if exit_when else "."))


def one(ctx: Any, i: int, ticker: str, strat: dict[str, Any], sig: dict[str, Any], row: pd.Series,
        ref: float | None = None) -> dict[str, Any]:
    """A full plan for one fired signal: entry, stop, the TP ladder, size, holding time, thesis and the case against.
    `ref` is the reference entry when it is not the session's close (the scan's last hourly close)."""
    from lemma.portfolio import risk as riskmod
    from lemma.strategies.spec import load_spec

    kind, pc, tc = strat["kind"], ctx.cfg["picks"][strat["kind"]], ctx.cfg["picks"]["targets"]
    bands = ctx.idx_cfg["tick_size_bands"]
    spec = load_spec(ROOT / strat["spec"])
    close = float(ref or ctx.raw_close(i)[ticker])
    tk = float(signals.tick(close, bands))
    stop_d = max(tk, round(float(sig["stop_dist"]) / tk) * tk)
    own = sig.get("target_dist")
    # a strategy with no fixed target (it exits on a rule) gets the larger of 3R and Rassam's minimum gain for the kind
    final_d = float(own) if own and math.isfinite(own) else max(3 * stop_d, close * float(pc["min_gain_pct"]) / 100)
    final_d = max(tk, math.ceil(round(final_d / tk, 9)) * tk)
    manage = spec.exit.get("manage") or {}
    parts = manage.get("partials") or []

    def make(lots_: int | None) -> list[dict[str, Any]]:
        return (managed_ladder(close, stop_d, final_d, lots_, bands, parts) if parts
                else ladder(close, stop_d, final_d, lots_, bands, tc))
    tps = make(None)
    blended = sum(t["price"] for t in tps) / len(tps)  # equal parts at each level: the average exit if all are reached
    try:
        sized = riskmod.plan(f"IDX:{ticker}", "long", close, close - stop_d, [blended], float(ctx.cfg["paper_equity_idr"]))
    except ValueError as e:
        sized = {"ok": False, "checks": [{"id": "plan", "label": str(e), "pass": False}]}
    lots = sized.get("lots")
    if lots:
        tps = make(int(lots))
    from lemma.backtest.timing import days_to_target
    from lemma.screener.tradegrade import grade_trade

    trades = _trades_of(strat)
    for t in tps:  # how often, and how fast, this strategy's own trades reached the level (backtest/timing.py)
        t["timing"] = days_to_target(trades, t["r"], strat["tf"])
    n_rules, weights = len(spec.long.rules), sum(float(c.get("weight", 1)) for c in spec.long.confluences)
    met = (n_rules + float(sig.get("confluence") or 0)) / (n_rules + weights) if n_rules + weights else None
    b = ctx.bars(ticker, i)
    c_ = b["close"][: i + 1]
    c_ = c_[np.isfinite(c_)]
    flags = {"above MA20": bool(c_[-1] > c_[-20:].mean()), "above MA50": bool(c_[-1] > c_[-50:].mean()),
             "MA50 rising": bool(len(c_) > 60 and c_[-50:].mean() > c_[-60:-10].mean()),
             "money flowing in": bool(float(ctx.f["flow20"][ticker].iloc[i]) > 0)}
    atr_pct = float(ctx.f["atrp"][ticker].iloc[i]) * 100
    tg = grade_trade({"entry": close, "stop": close - stop_d, "targets": [t["price"] for t in tps], "atr_pct": atr_pct,
                      "value_traded": float(row.get("value20", 0) or 0), "market": "idx"},
                     strat["grade"], met, flags)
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
        "confluence": sig.get("confluence"), "conditions_met_pct": None if met is None else round(100 * met),
        "trade_grade": tg["grade"], "trade_score": tg["score"], "risk": tg["risk"], "trade_why": ". ".join(tg["why"]),
        "manage": manage_text(manage, close, stop_d, _px),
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


def screened(ctx: Any, i: int, r: pd.DataFrame, strats: list[dict[str, Any]]) -> dict[str, Any]:
    """The Screener's intraday and swing scans of session `i` as picks: each stock's best row per kind, in the scan's
    order, with its entry, stop, target, trade grade and risk, and for swing the stock's rank and chance (`stock_rank`,
    screener/idx_order.py). {kind: [...], "bars": {(ticker, tf): df}, "note"}."""
    import time

    from lemma.brief.build import flow_label
    from lemma.screener import scan

    day = ctx.dates[i].date()
    # bars up to the end of this session, so a later rebuild cannot use a bar this brief could not have seen
    now = min(time.time(), (ctx.dates[i] + pd.Timedelta(days=1)).tz_localize("Asia/Jakarta").timestamp())
    by_spec = {s["spec"]: s for s in strats}
    out: dict[str, Any] = {k: [] for k in PICK_KINDS}
    bars: dict[tuple[str, str], pd.DataFrame] = {}
    problems: list[str] = []
    stale, order = 0, ""
    for kind in ("intraday", "swing"):
        try:
            res = scan.scan("idx", kind, now=now)
        except Exception as e:  # noqa: BLE001 - one scan failing must not stop the brief; the note says so
            problems.append(f"the {kind} scan could not run ({type(e).__name__}: {str(e)[:100]})")
            continue
        order += " Swing: " + about["note"] if (about := res.get("stock_order")) else ""
        if res["errors"]:
            problems.append(f"{len(res['errors'])} {kind} checks could not run (first: {res['errors'][0]})")
        rows: dict[str, dict[str, Any]] = {}
        for row in res["rows"]:
            if pd.Timestamp(row["bar_time"], unit="s", tz="UTC").tz_convert("Asia/Jakarta").date() != day:
                stale += 1  # no bar this session (halted, or the source is late): not this session's setup
            else:
                rows.setdefault(row["symbol"], row)
        for tf in {x["tf"] for x in rows.values()} - set(SWING_TFS):
            got: dict[tuple[str, str], pd.DataFrame] = {}
            scan._stock_hourly([{"symbol": s} for s, x in rows.items() if x["tf"] == tf], [tf], now, got, problems)
            bars.update({(s.partition(":")[2], f): df for (s, f), df in got.items()})
        for row in rows.values():
            t, pl, strat = row["symbol"].partition(":")[2], row["plan"], by_spec[row["spec"]]
            if row["tf"] in SWING_TFS:
                bars[(t, row["tf"])] = _frame(ctx, i, t, row["tf"])
            if (t, row["tf"]) not in bars:
                continue  # its bars failed to load again: `problems` names it
            f5, f20 = (float(ctx.f[k][t].iloc[i]) for k in ("flow5", "flow20"))
            facts = r.loc[t] if t in r.index else pd.Series(
                {"value20": row["plan"]["value_traded"], "tier": "not liquid",
                 "label": flow_label(0.6 * f20 + 0.4 * f5, ctx.cfg["flow_labels"])})
            p = one(ctx, i, t, strat, {"stop_dist": pl["entry"] - pl["stop"], "target_dist": pl["targets"][-1] - pl["entry"]},
                    facts, ref=pl["entry"])
            if pl.get("target_note"):
                p["plan"]["target_from"] = pl["target_note"]
            p.update(fired=row["fired"], met=row["met"], total=row["total"], trade_grade=row["grade"],
                     trade_score=row["score"], risk=row["risk"], trade_why=". ".join(row["why"]),
                     conditions_met_pct=round(100 * row["share"]), scan=row, stock_rank=row.get("stock_rank"))
            if not row["fired"]:
                p["thesis"] = (f"{strat['name']} (grade {strat['grade'] or 'none'}) is setting up: {row['met']} of "
                               f"{row['total']} conditions hold. "
                               + " ".join(str(yaml.safe_load((ROOT / strat["spec"]).read_text(encoding="utf-8"))
                                              .get("summary") or "").split())).strip()
            if row["fired"] and (es := pl.get("entry_stop")):  # the plan's entry is an order, not this close (entry.stop)
                p["thesis"] += (f" It is bought only on a buy stop at {_px(pl['entry'])}, live for {es['within_bars']} "
                                "sessions: no fill, no trade.")
            out[strat["kind"]].append(p)
    n = {k: len(out[k]) for k in PICK_KINDS}
    on = sum(p["fired"] for k in PICK_KINDS for p in out[k])
    note = (f"The Screener picked {n['intraday']} intraday, {n['swing']} swing and {n['bagger']} bagger setups on bars to "
            f"{day}: {on} with the entry on, {sum(n.values()) - on} still setting up.")
    if stale:
        note += f" {stale} scan row{'s' if stale != 1 else ''} had no bar that session and {'are' if stale != 1 else 'is'} left out."
    note += order
    if problems:
        note += f" Problems: {'; '.join(problems[:3])}."
    return {**out, "bars": bars, "note": note}


def _px(v: float) -> str:
    return f"{v:,.0f}" if float(v).is_integer() else f"{v:,.2f}"


def _quiet_note(live: list[dict[str, Any]], day: pd.Timestamp) -> str | None:
    """Why no strategy fired, when the reason is the market and not the stocks: a breadth rule no stock can meet.
    Standing aside under 40% breadth is the measured rule (vault: 2026-11-26 Four new IDX ideas, event study)."""
    from lemma.data import breadth

    hits = [(s, m) for s in live if (t := s.get("today")) and t["pass"] == 0 and (m := BREADTH_RULE.search(t["rule"] or ""))]
    if not hits:
        return None
    n, needs = int(hits[0][1].group(1)), sorted({float(m.group(2)) for _, m in hits})
    table = breadth.table("idx")
    row = table[f"above{n}"][:day] if table is not None and f"above{n}" in table else pd.Series(dtype=float)
    now = f"is {float(row.iloc[-1]):.0%}" if len(row) and np.isfinite(row.iloc[-1]) else "is too low"
    need = f"{needs[0]:.0%}" + (f" to {needs[-1]:.0%}" if needs[-1] != needs[0] else "")
    rest = len(live) - len(hits)
    return (f"No picks: market breadth {now} (IDX stocks above their {n}-day average) and {len(hits)} of {len(live)} "
            f"strategies only buy above {need}" + (f"; the other {rest} found no setup." if rest else "."))


def build(ctx: Any, i: int, r: pd.DataFrame, strats: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    """Picks for session `i`. `r` is that day's frame of liquid stocks (build.day_frame)."""
    from lemma.screener import hunt

    pcfg = ctx.cfg["picks"]
    floor = str(pcfg.get("min_grade", "C"))
    strats = strategies(floor) if strats is None else strats
    found: dict[str, dict[str, dict[str, Any]]] = {k: {} for k in PICK_KINDS}
    skipped, failed = 0, {}  # failed: strategy name -> the first reason a rule could not run
    fetched: dict[tuple[str, str], pd.DataFrame | None] = {}  # hourly downloads, shared by the intraday strategies
    for s in (x for x in strats if x["eligible"]):  # best grade first: a stock keeps its best strategy's plan
        pc = pcfg[s["kind"]]
        ok = r[(r["value20"] >= float(pc["min_value"])) & (r["close"] >= float(pc["min_price"]))]
        scanned, fired, passes = 0, 0, {}  # passes: entry rule -> stocks where it holds on this close
        for t in ok.index:
            if t in found[s["kind"]]:
                continue
            df = _frame(ctx, i, t, s["tf"], fetched)
            if df is None or len(df) < MIN_BARS:
                continue
            state: dict[str, Any] = {}
            try:
                sig = hunt.strategy_signal(s["spec"], df, "long", 1, state=state)
            except (ValueError, KeyError, ArithmeticError) as e:
                skipped += 1  # the strategy's rules cannot run on this stock's bars (too short for an indicator)
                failed.setdefault(s["name"], f"{type(e).__name__}: {str(e)[:120]}")
                continue
            scanned += 1
            for rule, holds in state.get("rules", []):
                passes[rule] = passes.get(rule, 0) + holds
            if sig:
                fired += 1
                found[s["kind"]][t] = one(ctx, i, t, s, sig, r.loc[t])
        # the rule the fewest stocks meet is what kept it quiet; on a tie the market-wide rule is the reason to show
        tight = min(passes, key=lambda k: (passes[k], not BREADTH_RULE.search(k))) if passes else None
        s["today"] = {"scanned": scanned, "fired": fired, "rule": tight, "pass": passes[tight] if tight else None}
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
    if live and not any(out[k] for k in PICK_KINDS):
        note = _quiet_note(live, ctx.dates[i]) or note
    if failed:  # an error must not read as a quiet day (2026-11-28: breadth() failed on every stock, silently)
        name, why = next(iter(failed.items()))
        note += (f" {skipped} check{'s' if skipped != 1 else ''} could not run, in {len(failed)} "
                 f"strateg{'y' if len(failed) == 1 else 'ies'} (first: {name}: {why}).")
    return {**out, "min_grade": floor, "strategies": strats, "note": note, "skipped": skipped}
