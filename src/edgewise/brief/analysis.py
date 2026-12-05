"""The reading beside each Brief pick: verdict, what is missing, what the chart shows, what is wrong, what to do.

Plain arithmetic on the closed bars the Screener's scan used, its row and the pick's plan. No AI, no network.
"""

from __future__ import annotations

import math
import re
from typing import Any

import pandas as pd

from edgewise.strategies.expr import Evaluator, ExprError

COMPARE = re.compile(r"^([^<>=]+?)\s*(<=|>=|<|>)\s*([^<>=]+)$")
WORDS = {">": "above", ">=": "at least", "<": "below", "<=": "at most"}


def _n(v: float) -> str:
    return f"{v:,.0f}" if abs(v) >= 100 else f"{v:.3g}"


def evaluator(spec: Any, df: pd.DataFrame) -> Evaluator:
    """An evaluator that knows the strategy's own indicators, as build_signals sets them up."""
    ev = Evaluator(df)
    for name, expr in spec.indicators.items():
        val = ev.eval(expr)
        ev.vars[name] = val if isinstance(val, pd.Series) else pd.Series(val, index=df.index)
    return ev


def gap(ev: Evaluator, spec: Any, rule: str) -> str:
    """An unmet rule with its numbers on the last bar ("now 6,025, needs above 6,100") when it is one comparison."""
    expr = str(spec.indicators.get(rule, rule))
    m = COMPARE.match(expr)
    if not m or re.search(r"\b(and|or|not)\b", expr):
        return rule
    try:
        a, b = (float(v.iloc[-1]) if isinstance(v, pd.Series) else float(v) for v in (ev.eval(m[1]), ev.eval(m[3])))
    except (ExprError, TypeError, ValueError):
        return rule
    if not (math.isfinite(a) and math.isfinite(b)):
        return rule
    if b_ := re.fullmatch(r"breadth\((\d+)\)", m[1]):  # hourly bars use the last finished day's breadth
        return (f"Market breadth: {a:.0%} of IDX stocks were above their {b_[1]}-day average, "
                f"needs {WORDS[m[2]]} {b:.0%}")
    x, y = _n(a), _n(b)
    if x == y and a != b:  # "now 2, needs below 2" says nothing: show enough digits to tell them apart
        x, y = f"{a:,.4f}", f"{b:,.4f}"
    away = f" ({100 * (b / a - 1):+.1f}% from the close)" if m[1] == "close" and a > 0 else ""
    return f"{rule}: now {x}, needs {WORDS[m[2]]} {y}{away}"


def analyse(row: dict[str, Any], spec: Any, df: pd.DataFrame, pick: dict[str, Any], chart: dict[str, Any],
            card: dict[str, Any]) -> dict[str, Any]:
    """`row` = the scan's row, `df` = the bars it read, `chart` = the chart shown (its averages and levels), `card` = the
    stock's daily page (money flow, liquidity)."""
    bar = "hourly" if pick["kind"] == "intraday" else "daily"
    pl, entry = pick["plan"], pick["plan"]["entry"]
    stop, last_tp = pl["stop"], pl["targets"][-1]["price"]
    ev = evaluator(spec, df)
    when = {c["name"]: c["when"] for c in spec.long.confluences}
    rules = [m for m in row["missing"] if m in spec.long.rules]
    extras = [m for m in row["missing"] if m not in spec.long.rules]
    needs = [gap(ev, spec, m) for m in rules]
    if not row["fired"] and not rules:
        needs = [f"more supporting conditions (a score of {spec.long.min_score:g} is needed)"]
    optional = [f"{m} ({gap(ev, spec, when[m])})" if m in when else m for m in extras]

    if row["fired"]:
        verdict = f"Entry on: every entry rule of {row['strategy']} holds on the last closed {bar} bar."
        do = (f"Paper plan: buy at the next open, about {_n(entry)}, stop {_n(stop)}, last target {_n(last_tp)}. "
              "Skip it if it opens at or below the stop.")
    else:
        verdict = f"Not a buy yet: {row['met']} of {row['total']} conditions hold. It is setting up."
        do = (f"Wait for {'an' if bar == 'hourly' else 'a'} {bar} close that meets every entry rule, then scan again: the entry, stop and target move "
              "with that close. The levels shown are from the last close.")

    reads: list[dict[str, Any]] = []
    c = float(df["close"].iloc[-1])
    avg = {n: next((v for v in reversed(chart[f"ma{n}_line"]) if v is not None), None) for n in (20, 50, 200)}
    up = [f"MA{n}" for n, v in avg.items() if v is not None and c > v]
    down = [f"MA{n}" for n, v in avg.items() if v is not None and c <= v]
    reads.append({"label": "Trend", "tone": "up" if up and not down else "dn" if down and not up else None,
                  "text": "; ".join(x for x in (f"above {', '.join(up)}" if up else "",
                                                f"at or below {', '.join(down)}" if down else "") if x) or "too few bars"})
    sup = chart["supports"][0]["price"] if chart["supports"] else None
    res = chart["resistances"][0]["price"] if chart["resistances"] else None
    near = [f"{name} {_n(v)} ({100 * (v / entry - 1):+.1f}%)" for name, v in (("support", sup), ("resistance", res)) if v]
    reads.append({"label": "Levels", "tone": None, "text": "nearest " + ", ".join(near) if near else "none found"})
    reads.append({"label": "Volume and flow", "tone": None, "text": card["flow_note"]})
    flags = {k.replace("_", " "): bool(v) for k, v in row["flags"].items()}
    if flags:
        yes, no = [k for k, v in flags.items() if v], [k for k, v in flags.items() if not v]
        reads.append({"label": "Chart checks", "tone": None,
                      "text": f"{len(yes)} of {len(flags)} agree" + (f"; against: {', '.join(no)}" if no else "")})
    if (eta := row.get("eta")) and eta.get("hit_pct") is not None:
        days = f", in a median of {eta['median_days']:g} {eta['unit']}" if eta.get("median_days") is not None else ""
        reads.append({"label": "Past trades", "tone": None,
                      "text": f"{eta['hit_pct']:.0f}% of the strategy's {eta['n']} test trades reached {eta['level_r']:g}R{days}"})

    wrong: list[str] = []
    if res and entry < res < last_tp:
        wrong.append(f"Resistance at {_n(res)} comes before the last target, {(res - entry) / (entry - stop):.1f}R from entry.")
    if sup and stop >= sup:
        wrong.append(f"The stop {_n(stop)} is not below support at {_n(sup)}, so a dip to support would hit it.")
    if card["tier"] == "not liquid":
        wrong.append(f"Thin trading: about Rp{row['plan']['value_traded'] / 1e9:.1f} bn a day, below the Brief's liquidity floor.")
    if row["risk"] in ("high", "very high"):
        wrong.append(f"The Screener rates the risk {row['risk']}.")
    if row.get("pump"):
        wrong.append(f"Pump flag: {row['pump']}.")
    failed = [x["label"] for x in pick["risk_checks"] if not x["pass"]]
    if failed:
        wrong.append(f"Risk check fails: {'; '.join(failed)}.")
    if row["strategy_grade"] not in ("A", "B"):
        wrong.append(f"The strategy is graded {row['strategy_grade'] or 'none'}: it has not passed every backtest gate.")
    return {"verdict": verdict, "needs": needs, "optional": optional, "reads": reads, "wrong": wrong, "do": do,
            "bar": bar}
