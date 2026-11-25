"""Strategy specs written in YAML (strategies/*.yaml) → validated → signal frame.

A spec says WHAT to trade (rules + confluences + exits + risk); the engine says HOW it fills.
Signals are computed on bar close; the engine fills them at the NEXT bar's open (no lookahead).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import yaml

from edgewise.strategies.expr import Evaluator, ExprError
from edgewise.ta import indicators as ind

ROOT = Path(__file__).resolve().parents[3]


@dataclass
class Side:
    rules: list[str] = field(default_factory=list)
    confluences: list[dict[str, Any]] = field(default_factory=list)
    min_score: float = 0.0


@dataclass
class StrategySpec:
    name: str
    path: Path | None
    market: str
    symbols: list[str]
    timeframe: str
    start: str | None
    end: str | None
    indicators: dict[str, str]
    long: Side | None
    short: Side | None
    exit: dict[str, Any]
    risk: dict[str, Any]
    costs: Any
    spec_note: str | None = None
    status: str = "idea"
    raw: dict[str, Any] = field(default_factory=dict)

    @property
    def slug(self) -> str:
        return re.sub(r"[^a-z0-9]+", "-", self.name.lower()).strip("-")


def _side(d: dict | None) -> Side | None:
    if not d:
        return None
    conf = d.get("confluences") or {}
    items = conf.get("items", []) if isinstance(conf, dict) else list(conf)
    min_score = float(conf.get("min_score", 0)) if isinstance(conf, dict) else 0.0
    return Side(rules=[str(r) for r in d.get("rules", []) or []],
                confluences=[{"name": i.get("name") or i["when"], "when": str(i["when"]),
                              "weight": float(i.get("weight", 1))} for i in items],
                min_score=min_score)


def spec_params(d: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """`params:` block → {name: {"default": v, "grid": [...]}}. A bare value means default only, no grid."""
    out = {}
    for name, v in (d.get("params") or {}).items():
        if isinstance(v, dict):
            out[str(name)] = {"default": v.get("default"), "grid": list(v.get("grid") or [v.get("default")])}
        else:
            out[str(name)] = {"default": v, "grid": [v]}
    return out


def _fill(node: Any, values: dict[str, Any]) -> Any:
    """Replace {name} placeholders in every string of the spec with parameter values (recursive)."""
    if isinstance(node, str):
        return re.sub(r"\{(\w+)\}", lambda m: str(values[m.group(1)]) if m.group(1) in values else m.group(0), node)
    if isinstance(node, list):
        return [_fill(x, values) for x in node]
    if isinstance(node, dict):
        return {k: (v if k == "params" else _fill(v, values)) for k, v in node.items()}
    return node


def _number(v: Any) -> Any:
    """'2.5' → 2.5 after templating, so numeric fields (target value, risk %) stay numbers."""
    if isinstance(v, str):
        try:
            return int(v) if re.fullmatch(r"-?\d+", v) else float(v) if re.fullmatch(r"-?\d*\.\d+", v) else v
        except ValueError:
            return v
    if isinstance(v, dict):
        return {k: _number(x) for k, x in v.items()}
    return v


def load_spec(path: str | Path, overrides: dict[str, Any] | None = None) -> StrategySpec:
    """Load a strategy YAML. `params:` defaults (or `overrides`, used by the improver) fill {name} placeholders."""
    path = Path(path).resolve()
    d = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    params = spec_params(d)
    if params:
        values = {k: v["default"] for k, v in params.items()} | (overrides or {})
        d = _fill(d, values)
        d["exit"] = _number(d.get("exit"))
        d["params_used"] = values
    for key in ("name", "market", "symbols", "timeframe"):
        if key not in d:
            raise ValueError(f"{path}: missing required field '{key}'")
    if not d.get("long") and not d.get("short") and not d.get("orders"):
        raise ValueError(f"{path}: define at least one of long: / short: / orders:")
    return StrategySpec(
        name=d["name"], path=path, market=d["market"],
        symbols=list(d["symbols"]) if isinstance(d["symbols"], list) else [d["symbols"]],
        timeframe=str(d["timeframe"]), start=_s(d.get("start")), end=_s(d.get("end")),
        indicators={str(k): str(v) for k, v in (d.get("indicators") or {}).items()},
        long=_side(d.get("long")), short=_side(d.get("short")),
        exit=d.get("exit") or {"stop": {"type": "atr", "mult": 1.5}, "target": {"type": "rr", "value": 2}},
        risk=d.get("risk") or {}, costs=d.get("costs", "market"),
        spec_note=d.get("spec_note"), status=d.get("status", "idea"), raw=d)


def _s(v: Any) -> str | None:
    return None if v in (None, "", "null") else str(v)


def build_signals(spec: StrategySpec, df: pd.DataFrame) -> pd.DataFrame:
    """Return df + indicator columns + long_entry/short_entry, scores, stop/target distances."""
    ev = Evaluator(df)
    out = df.copy()
    for name, expr in spec.indicators.items():
        try:
            val = ev.eval(expr)
        except ExprError as e:
            raise ExprError(f"indicator '{name}': {e}") from None
        val = val if isinstance(val, pd.Series) else pd.Series(val, index=df.index)
        ev.vars[name] = val
        out[name] = val

    for side_name, side in (("long", spec.long), ("short", spec.short)):
        if side is None:
            out[f"{side_name}_entry"] = False
            out[f"{side_name}_score"] = 0.0
            continue
        setup = pd.Series(True, index=df.index)
        for r in side.rules:
            setup &= ev.eval_bool(r)
        score = pd.Series(0.0, index=df.index)
        for c in side.confluences:
            hit = ev.eval_bool(c["when"])
            out[f"{side_name}_conf::{c['name']}"] = hit
            score += hit.astype(float) * c["weight"]
        out[f"{side_name}_setup"] = setup
        out[f"{side_name}_score"] = score
        out[f"{side_name}_entry"] = setup & (score >= side.min_score)

    exit_when = spec.exit.get("exit_when")
    out["exit_long"] = ev.eval_bool(exit_when) if exit_when and spec.long else False
    exit_short = spec.exit.get("exit_short_when")
    out["exit_short"] = ev.eval_bool(exit_short) if exit_short and spec.short else False

    out["stop_dist"] = _stop_distance(spec.exit.get("stop", {}), out, ev)
    # optional exit.stop_short: a separate stop distance for shorts (e.g. "swing_high(3) - close"); default = stop
    stop_short = spec.exit.get("stop_short")
    out["stop_dist_short"] = _stop_distance(stop_short, out, ev) if stop_short else out["stop_dist"]
    return out


def _stop_distance(stop: dict, df: pd.DataFrame, ev: Evaluator) -> pd.Series:
    kind = stop.get("type", "atr")
    if kind == "atr":
        return ind.atr(df, int(stop.get("length", 14))) * float(stop.get("mult", 1.5))
    if kind == "percent":
        return df["close"] * float(stop.get("value", 2.0)) / 100
    if kind == "expr":  # distance from close, e.g. "close - swing_low(3)"
        return ev.eval(stop["value"]).abs()
    raise ValueError(f"unknown stop type '{kind}' (atr | percent | expr)")


def target_distance(target: dict, stop_dist: float, close: float, atr_v: float | None = None) -> float:
    kind = (target or {}).get("type", "rr")
    v = float((target or {}).get("value", (target or {}).get("mult", 2.0)))
    if kind == "rr":
        return stop_dist * v
    if kind == "percent":
        return close * v / 100
    if kind == "atr":
        return (atr_v or stop_dist) * v
    if kind == "none":
        return np.inf
    raise ValueError(f"unknown target type '{kind}' (rr | percent | atr | none)")


def validate(spec: StrategySpec, df: pd.DataFrame) -> list[str]:
    """Return a list of problems (empty = OK). Runs every expression on the data."""
    problems: list[str] = []
    try:
        sig = build_signals(spec, df)
    except (ExprError, ValueError) as e:
        return [str(e)]
    for side in ("long", "short"):
        if getattr(spec, side) is not None and int(sig[f"{side}_entry"].sum()) == 0:
            problems.append(f"{side}: rules never all true on this data. Loosen rules or check names.")
    if spec.raw.get("orders"):  # stop-order mode (backtest/orders.py): check keys, expressions and that orders get placed
        from edgewise.backtest.orders import validate_orders

        problems += validate_orders(spec, df)
    return problems


KINDS = ("swing", "intraday", "bagger")


def trade_kind(raw: dict[str, Any] | None, timeframe: str | None = None) -> str:
    """The YAML's `kind:` (swing | intraday | bagger), else swing on daily or weekly bars and intraday below that."""
    k = str((raw or {}).get("kind") or "").strip().lower()
    if k in KINDS:
        return k
    return "swing" if (timeframe or (raw or {}).get("timeframe")) in ("1d", "1w") else "intraday"
