"""Strategy specs written in YAML (strategies/*.yaml) → validated → signal frame.

A spec says WHAT to trade (rules + confluences + exits + risk); the engine says HOW it fills.
Signals are computed on bar close; the engine fills them at the NEXT bar's open (no lookahead).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import date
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
    if bad := (check_manage((d.get("exit") or {}).get("manage")) + check_entry(d.get("entry"), bool(d.get("short")))
               + check_route(d.get("paper_route"))):
        raise ValueError(f"{path}: {'; '.join(bad)}")
    return StrategySpec(
        name=d["name"], path=path, market=d["market"],
        symbols=list(d["symbols"]) if isinstance(d["symbols"], list) else [d["symbols"]],
        timeframe=str(d["timeframe"]), start=_s(d.get("start")), end=_s(d.get("end")),
        indicators={str(k): str(v) for k, v in (d.get("indicators") or {}).items()},
        long=_side(d.get("long")), short=_side(d.get("short")),
        exit=d.get("exit") or {"stop": {"type": "atr", "mult": 1.5}, "target": {"type": "rr", "value": 2}},
        risk=d.get("risk") or {}, costs=d.get("costs", "market"),
        spec_note=d.get("spec_note"), status=d.get("status", "idea"), raw=d)


MANAGE_KEYS = {"partials", "breakeven_at_r", "lock", "take_early", "trail"}


def check_entry(entry: Any, short: bool = False) -> list[str]:
    """Problems in `entry:` (empty = OK): `limit: {at, within_bars}` (D-136), `confirm: {tf, within_bars, trigger,
    stop}` (a lower-timeframe confirmation) or `stop: {within_bars}` (a buy stop above the signal bar's high, D-164),
    one of the three (backtest/engine.py). `short`: the spec has a short side."""
    if entry is None:
        return []
    if not isinstance(entry, dict) or set(entry) - {"limit", "confirm", "stop"} or len(entry) > 1:
        return ["entry: one of 'limit: {at, within_bars}', 'confirm: {tf, within_bars, trigger, stop}' or 'stop: {within_bars}'"]
    if "stop" in entry:
        st = entry["stop"]
        ok = isinstance(st, dict) and set(st) == {"within_bars"} and isinstance(st["within_bars"], int) and st["within_bars"] >= 1
        return [] if ok else ["entry.stop needs only 'within_bars' (a whole number, 1 or more)"]
    if "confirm" in entry:
        cf = entry["confirm"]
        if not (isinstance(cf, dict) and isinstance(cf.get("tf"), str) and isinstance(cf.get("trigger"), str)
                and isinstance(cf.get("stop"), (dict, str))):
            return [("entry.confirm needs 'tf' (the lower timeframe, e.g. 1h), 'within_bars', 'trigger' (a DSL rule on "
                     "those bars) and 'stop' (a stop distance like exit.stop, or a DSL expression, on those bars)")]
        bars = cf.get("within_bars")
        out = [] if isinstance(bars, int) and bars >= 1 else ["entry.confirm.within_bars must be a whole number, 1 or more"]
        if extra := set(cf) - {"tf", "within_bars", "trigger", "stop", "trigger_short", "stop_short"}:
            out.append(f"entry.confirm: unknown keys {sorted(extra)}")
        return out + (["entry.confirm needs 'trigger_short' for the short side"]
                      if short and not isinstance(cf.get("trigger_short"), str) else [])
    lim = entry.get("limit") or {}
    try:
        at, bars = float(lim["at"]), lim["within_bars"]
    except (KeyError, TypeError, ValueError):
        return ["entry.limit needs 'at' (0-1, of the way from the signal close to the stop) and 'within_bars'"]
    out = [] if 0 < at < 1 else ["entry.limit.at must be between 0 and 1"]
    return out + ([] if isinstance(bars, int) and bars >= 1 else ["entry.limit.within_bars must be a whole number, 1 or more"])


def check_manage(man: Any) -> list[str]:
    """Problems in `exit.manage` (empty = OK). A typo here would silently leave a trade unmanaged."""
    if man is None:
        return []
    if not isinstance(man, dict):
        return ["exit.manage must be a block of settings"]
    out = [f"exit.manage: unknown key '{k}' (use {', '.join(sorted(MANAGE_KEYS))})" for k in man if k not in MANAGE_KEYS]
    try:
        parts = [(float(x["at_r"]), float(x["pct"])) for x in man.get("partials") or []]
        if any(r <= 0 or p <= 0 for r, p in parts) or sum(p for _, p in parts) > 100:
            out.append("exit.manage.partials: at_r and pct must be above 0, and pct must add up to 100 or less")
        if any(float(x["at_r"]) <= float(x["to_r"]) or float(x["to_r"]) < 0 for x in man.get("lock") or []):
            out.append("exit.manage.lock: to_r must be 0 or more and below at_r (the stop stays behind the price)")
        early = man.get("take_early") or {}
        if early and not (early.get("long") or early.get("short")):
            out.append("exit.manage.take_early: give a rule for long or short")
        if float(early.get("min_r", 0.5)) < 0:
            out.append("exit.manage.take_early: min_r must be 0 or more")
    except (KeyError, TypeError, ValueError) as e:
        out.append(f"exit.manage: missing or non-numeric value ({e})")
    return out


def check_route(route: Any) -> list[str]:
    """Problems in `paper_route` (D-188). Only `since` is set per strategy; its limits live in config/risk.yaml."""
    if route is None:
        return []
    if not isinstance(route, dict) or set(route) != {"since"}:
        return ["paper_route takes exactly one key, since: <YYYY-MM-DD> (its limits are in config/risk.yaml)"]
    try:
        date.fromisoformat(str(route["since"]))
    except ValueError:
        return [f"paper_route.since must be a date like 2026-12-12, not {route['since']!r}"]
    return []


def manage_text(manage: dict[str, Any] | None, entry: float, stop_dist: float, px: Any, side: str = "long") -> str | None:
    """The strategy's stop moves and early take-profit in words (exit.manage, without the partials), or None."""
    man, d = manage or {}, 1 if side == "long" else -1

    def at(r: float) -> str:
        return f"+{r:g}R ({px(entry + d * r * stop_dist)})"
    out = []
    if man.get("breakeven_at_r") is not None:
        out.append(f"move the stop to break-even ({px(entry)}) after {at(float(man['breakeven_at_r']))}")
    for x in sorted(man.get("lock") or [], key=lambda x: float(x["at_r"])):
        out.append(f"SL+: move the stop to {at(float(x['to_r']))} after {at(float(x['at_r']))}")
    tr = man.get("trail") or {}
    if float(tr.get("mult") or 0) > 0:
        out.append(f"trail it {float(tr['mult']):g}x ATR({int(tr.get('length', 14))}) from the best price"
                   + (f" once the trade reaches +{float(tr.get('after_r') or 0):g}R" if tr.get("after_r") else ""))
    early = man.get("take_early") or {}
    if early.get(side):
        out.append(f"take profit early if the trade is at least +{float(early.get('min_r', 0.5)):g}R at a close and {early[side]}")
    text = "; ".join(out)
    return text[0].upper() + text[1:] + "." if text else None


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
        for k, r in enumerate(side.rules):
            hit = ev.eval_bool(r)
            out[f"{side_name}_rule::{k}"] = hit  # kept so a scan can say which rule stopped a quiet bar
            setup &= hit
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

    early = (spec.exit.get("manage") or {}).get("take_early") or {}
    for side_name in ("long", "short"):  # close a winner early when its rule turns true (engine.py checks the profit)
        rule = early.get(side_name) if getattr(spec, side_name) else None
        out[f"early_{side_name}"] = ev.eval_bool(rule) if rule else False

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
    if spec.exit.get("exit_when") and not spec.long:  # it would silently never run
        problems.append("exit.exit_when only closes longs, and this strategy has none. Use exit_short_when.")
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
