"""Per-strategy target rules: Rassam's own pass marks for each strategy, next to the backtest gates.

Asked for 2026-11-25: "make separate target rules for each strategy (also possible for the user to make rules
themselves, edit and delete them too)". They live in `config/targets.yaml`, one list per strategy file, and are edited
in the Strategy Tester or by hand. Each result (a single backtest or a stocks batch) is measured on its out-of-sample
trades and every target is marked met or missed when the result is served, so an edit shows at once.

Targets never replace `config/risk.yaml → backtest_gates`: a strategy still needs every gate and a forward test before
it counts as an edge (CLAUDE.md). Targets say whether it is the strategy Rassam wants.
"""

from __future__ import annotations

import math
import re
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[3]
FILE = ROOT / "config" / "targets.yaml"
MAX_RULES = 20
OPS = {">=": lambda a, b: a >= b, "<=": lambda a, b: a <= b}
SPEC_RE = re.compile(r"strategies/[A-Za-z0-9_./-]+\.yaml")

# metric -> label, unit. Every metric is measured on out-of-sample trades.
METRICS: dict[str, dict[str, str]] = {
    "trades": {"label": "Trades", "unit": ""},
    "win_rate_pct": {"label": "Win rate", "unit": "%"},
    "expectancy_r": {"label": "Expectancy per trade", "unit": "R"},
    "profit_factor": {"label": "Profit factor", "unit": ""},
    "avg_win_r": {"label": "Average winner", "unit": "R"},
    "avg_loss_r": {"label": "Average loser", "unit": "R"},
    "avg_trade_pct": {"label": "Average trade, net", "unit": "%"},
    "avg_win_pct": {"label": "Average winner, net", "unit": "%"},
    "avg_loss_pct": {"label": "Average loser, net", "unit": "%"},
    "max_drawdown_pct": {"label": "Max drawdown", "unit": "%"},
    "return_pct": {"label": "Return", "unit": "%"},
    "max_consec_losses": {"label": "Longest losing streak", "unit": ""},
    "avg_bars": {"label": "Average bars held", "unit": ""},
}


def load() -> dict[str, list[dict[str, Any]]]:
    try:
        data = yaml.safe_load(FILE.read_text(encoding="utf-8")) or {}
    except (OSError, yaml.YAMLError):
        return {}
    return {k: v for k, v in data.items() if isinstance(v, list)} if isinstance(data, dict) else {}


def rules_for(spec: str) -> list[dict[str, Any]]:
    return load().get(spec, [])


def clean(rules: Any) -> list[dict[str, Any]]:
    """Validated rules or ValueError with a message the user can act on."""
    if not isinstance(rules, list):
        raise ValueError("targets must be a list")  # noqa: TRY004 - one error type the route answers as a 400
    if len(rules) > MAX_RULES:
        raise ValueError(f"{len(rules)} targets is too many: the limit is {MAX_RULES} per strategy.")
    out = []
    for i, r in enumerate(rules, 1):
        if not isinstance(r, dict):
            raise ValueError(f"target {i} is not an object")  # noqa: TRY004 - one error type the route answers as a 400
        metric, op, value = r.get("metric"), r.get("op", ">="), r.get("value")
        if metric not in METRICS:
            raise ValueError(f"target {i}: unknown measure '{str(metric)[:40]}'. Use one of: {', '.join(METRICS)}.")
        if op not in OPS:
            raise ValueError(f"target {i}: the comparison must be >= or <=.")
        if isinstance(value, bool) or not isinstance(value, int | float) or not math.isfinite(value):
            raise ValueError(f"target {i}: the value must be a number.")
        note = str(r.get("note") or "").strip()[:160]
        out.append({"metric": metric, "op": op, "value": float(value), **({"note": note} if note else {})})
    return out


def save(spec: str, rules: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Replace one strategy's targets (an empty list removes them) and keep every other strategy's as written."""
    if not SPEC_RE.fullmatch(spec) or ".." in spec or not (ROOT / spec).is_file():
        raise ValueError(f"No strategy file '{spec[:80]}'.")
    rules = clean(rules)
    data = load()
    if rules:
        data[spec] = rules
    else:
        data.pop(spec, None)
    head = "".join(line + "\n" for line in FILE.read_text(encoding="utf-8").splitlines() if line.startswith("#")) \
        if FILE.exists() else ""
    body = yaml.safe_dump(dict(sorted(data.items())), sort_keys=False, allow_unicode=True, default_flow_style=None,
                          width=120)
    tmp = FILE.with_suffix(".yaml.tmp")
    tmp.write_text(head + body, encoding="utf-8")
    tmp.replace(FILE)
    return rules


def _num(v: Any) -> float | None:
    return float(v) if isinstance(v, int | float) and not isinstance(v, bool) and math.isfinite(v) else None


def measure_single(result: dict[str, Any]) -> dict[str, float | None]:
    """A saved single backtest's out-of-sample measures (net % per trade from its trades)."""
    s = (result.get("stats") or {}).get("oos") or {}
    cut = result.get("cut")
    oos = [t for t in result.get("trades") or [] if cut is not None and (t.get("entry_time") or 0) >= cut]
    pct = [100 * t["pnl"] / abs(t["entry"] * t["qty"]) for t in oos if t.get("qty") and t.get("entry")]
    wins, losses = [p for p in pct if p > 0], [p for p in pct if p <= 0]
    mean = (lambda xs: sum(xs) / len(xs) if xs else None)
    dd = _num(s.get("max_drawdown_pct"))
    return {"trades": _num(s.get("trades")), "win_rate_pct": _num(s.get("win_rate_pct")),
            "expectancy_r": _num(s.get("expectancy_r")), "profit_factor": _num(s.get("profit_factor")),
            "avg_win_r": _num(s.get("avg_win_r")), "avg_loss_r": _num(s.get("avg_loss_r")),
            "avg_trade_pct": mean(pct), "avg_win_pct": mean(wins), "avg_loss_pct": mean(losses),
            "max_drawdown_pct": abs(dd) if dd is not None else None, "return_pct": _num(s.get("return_pct")),
            "max_consec_losses": _num(s.get("longest_losing_streak")), "avg_bars": _num(s.get("avg_bars_held"))}


def measure_batch(job: dict[str, Any]) -> dict[str, float | None]:
    """A stocks batch's pooled out-of-sample measures (`detail.stats.oos`)."""
    s = ((job.get("detail") or {}).get("stats") or {}).get("oos") or {}
    out = {k: _num(s.get(k)) for k in METRICS}
    if out["max_drawdown_pct"] is not None:
        out["max_drawdown_pct"] = abs(out["max_drawdown_pct"])
    return out


def evaluate(spec: str, measures: dict[str, float | None]) -> list[dict[str, Any]]:
    """Each target of `spec` with the measured value and whether it is met (None when the result cannot measure it)."""
    out = []
    for r in rules_for(spec):
        actual = measures.get(r["metric"])
        met = None if actual is None else bool(OPS[r["op"]](actual, r["value"]))
        out.append({**r, **METRICS[r["metric"]], "actual": actual, "pass": met})
    return out
