"""The strategy catalog behind GET /api/strategies: one row per strategies/**/*.yaml, no backtests, no network.

A row carries the file's `summary:` (or a deterministic `auto_summary`), the vault note that explains it, its
version family (x.yaml / x-v2.yaml) and the newest saved result of the YAML as written.
"""

from __future__ import annotations

import contextlib
import re
from pathlib import Path
from typing import Any

import yaml

from edgewise.backtest import batch, service
from edgewise.strategies.spec import StrategySpec, load_spec, trade_kind

ROOT = Path(__file__).resolve().parents[3]
STRATEGIES = ROOT / "strategies"
NOTES = ROOT / "vault" / "10-Strategies" / "Strategies"
LATEST_KEYS = ("id", "symbol", "tf", "verdict", "gates_passed", "gates_total", "ran_at", "grade", "score", "synthetic")
_VERSION = re.compile(r"^(?P<family>.+?)-v(?P<n>\d+)$")


def _g(v: Any) -> str:
    return f"{v:g}" if isinstance(v, int | float) else str(v)


def _stop_text(stop: dict[str, Any]) -> str:
    kind = stop.get("type", "atr")
    if kind == "atr":
        return f"{_g(stop.get('mult', 1.5))} ATR({_g(stop.get('length', 14))})"
    if kind == "percent":
        return f"{_g(stop.get('value', 2.0))}% of price"
    return f"the distance `{stop.get('value')}`"


def _target_text(target: dict[str, Any]) -> str:
    kind, v = target.get("type", "rr"), target.get("value", target.get("mult", 2.0))
    return {"rr": f"target {_g(v)}R", "percent": f"target {_g(v)}% from entry", "atr": f"target {_g(v)} ATR from entry",
            "none": "no fixed target"}.get(kind, f"target {kind}")


def auto_summary(spec: StrategySpec) -> str:
    """Deterministic fallback (no AI): market, timeframe, the rules as written, stop, target and time stop."""
    out = [f"{', '.join(spec.symbols)} ({spec.market}) on the {spec.timeframe} chart."]
    for name, side in (("Long", spec.long), ("Short", spec.short)):
        if side is None:
            continue
        text = f"{name} when {'; '.join(side.rules) or 'no rule is set'}"
        if side.min_score and side.confluences:
            text += f", plus {_g(side.min_score)} of {len(side.confluences)} confluences"
        out.append(text + ".")
    ex = spec.exit or {}
    out.append(f"Stop {_stop_text(ex.get('stop') or {})}; {_target_text(ex.get('target') or {})}.")
    if ex.get("exit_when") or ex.get("exit_short_when"):
        out.append(f"Exits early when `{ex.get('exit_when') or ex.get('exit_short_when')}`.")
    if ex.get("soft_time_stop_bars"):
        out.append(f"From {_g(ex['soft_time_stop_bars'])} bars it closes on the first close in profit.")
    if ex.get("time_stop_bars"):
        out.append(f"Closes after {_g(ex['time_stop_bars'])} bars.")
    return " ".join(out)


def _frontmatter(path: Path) -> dict[str, Any]:
    try:
        parts = path.read_text(encoding="utf-8").split("---", 2)
        d = yaml.safe_load(parts[1]) if len(parts) == 3 and not parts[0].strip() else None
    except (OSError, yaml.YAMLError):
        return {}
    return d if isinstance(d, dict) else {}


def vault_notes() -> tuple[dict[str, str], dict[str, str]]:
    """({strategy yaml path: note path} from each note's `yaml:` or `code:` key, {note title: note path})."""
    by_file, by_title = {}, {}
    for p in sorted(NOTES.glob("*.md")):
        rel, fm = p.relative_to(ROOT).as_posix(), _frontmatter(p)
        by_title[p.stem] = rel
        for key in ("yaml", "code"):
            if isinstance(v := fm.get(key), str):
                by_file.setdefault(v.strip(), rel)
    return by_file, by_title


def _version(rel: str) -> tuple[str, int]:
    stem = Path(rel).with_suffix("")
    m = _VERSION.match(stem.name)
    return (stem.with_name(m["family"]).as_posix(), int(m["n"])) if m else (stem.as_posix(), 1)


def latest_results() -> dict[str, dict[str, Any]]:
    """Newest saved result per spec path. "(tuned)" runs are skipped: their parameters are not the YAML's own."""
    out: dict[str, dict[str, Any]] = {}
    for r in service.list_results():  # newest first
        if r.get("spec") and "-tuned__" not in (r.get("id") or ""):
            out.setdefault(r["spec"], {k: r.get(k) for k in LATEST_KEYS})
    return out


def catalog() -> list[dict[str, Any]]:
    paths = [p for p in sorted(STRATEGIES.rglob("*.yaml")) if not p.name.startswith("_")]
    specs: list[tuple[str, StrategySpec]] = []
    for p in paths:
        try:
            specs.append((p.relative_to(ROOT).as_posix(), load_spec(p)))
        except Exception:  # noqa: BLE001, S112 (one broken file must not hide the rest)
            continue
    families: dict[str, list[tuple[int, str]]] = {}
    for rel, _ in specs:
        fam, n = _version(rel)
        families.setdefault(fam, []).append((n, rel))
    by_file, by_title = vault_notes()
    latest = latest_results()
    stock_runs: dict[str, dict[str, Any]] = {}  # newest finished stocks batch per spec (IDX / NASDAQ tabs)
    with contextlib.suppress(Exception):  # the history must never hide the strategy list
        for j in batch.list_jobs(1000):
            if j["status"] == "done":
                stock_runs.setdefault(j["spec"], {k: j[k] for k in (
                    "job_id", "market", "universe", "mode", "filter", "verdict_word", "gates_passed", "gates_total",
                    "pooled_trades", "pooled_expectancy_r", "started")})
    rows = []
    for rel, s in specs:
        yaml_summary = s.raw.get("summary")
        has_summary = isinstance(yaml_summary, str) and bool(yaml_summary.strip())
        title = re.fullmatch(r"\[\[(.+?)(?:\|.*)?\]\]", str(s.spec_note or "").strip())
        fam, n = _version(rel)
        rows.append({
            "path": rel, "name": s.name, "market": s.market, "symbols": s.symbols, "timeframe": s.timeframe,
            "status": s.status, "kind": trade_kind(s.raw, s.timeframe),  # swing | intraday | bagger: the Tester label
            "summary": " ".join(yaml_summary.split()) if has_summary else auto_summary(s),
            "summary_auto": not has_summary,
            "note": by_file.get(rel) or (by_title.get(title[1]) if title else None),
            "version": {"family": Path(fam).name, "n": n, "siblings": [r for _, r in sorted(families[fam]) if r != rel]},
            "tunable": bool(s.raw.get("params")),  # the free parameter search needs a params: grid
            "latest": latest.get(rel), "latest_batch": stock_runs.get(rel)})
    return rows
