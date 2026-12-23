"""What a strategy does, step by step, with each idea it uses explained (GET /api/strategies/explain).

A strategy file's `explain:` list says what has to happen, in order: [{concept, role, text}]. The concepts come from
config/concepts.yaml (brief, schematic sketch) and their real-market examples from config/concept-examples.json
(scripts/concept_examples.py). A file without `explain:` falls back to its summary plus the concepts its DSL calls.
"""

from __future__ import annotations

import ast
import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[3]
CONCEPTS = ROOT / "config" / "concepts.yaml"
EXAMPLES = ROOT / "config" / "concept-examples.json"
ROLES = ("rule", "confluence", "filter", "entry", "exit")
_PARAM = re.compile(r"\{(\w+)\}")


@lru_cache(maxsize=1)
def _library(mtime: float) -> dict[str, dict[str, Any]]:
    return yaml.safe_load(CONCEPTS.read_text(encoding="utf-8")) or {}


def concepts() -> dict[str, dict[str, Any]]:
    return _library(CONCEPTS.stat().st_mtime)


def examples() -> dict[str, Any]:
    return json.loads(EXAMPLES.read_text(encoding="utf-8")) if EXAMPLES.exists() else {}


def _strings(x: Any) -> list[str]:
    if isinstance(x, str):
        return [x]
    if isinstance(x, dict):
        return [s for v in x.values() for s in _strings(v)]
    if isinstance(x, list):
        return [s for v in x for s in _strings(v)]
    return []


def dsl_calls(raw: dict[str, Any]) -> set[str]:
    """Every DSL function the file's expressions call (indicators, rules, confluences, exits, stop orders)."""
    calls: set[str] = set()
    for key in ("indicators", "long", "short", "exit", "filters", "orders"):
        for s in _strings(raw.get(key)):
            try:  # `{param}` placeholders are numbers at run time; plain words are names, not calls
                tree = ast.parse(_PARAM.sub("1", s).strip(), mode="eval")
            except SyntaxError:
                continue
            calls |= {n.func.id for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)}
    return calls


def concepts_called(raw: dict[str, Any]) -> list[str]:
    """Library concepts the file's DSL uses, in library order."""
    calls = dsl_calls(raw)
    return [cid for cid, c in concepts().items() if calls & set(c.get("dsl") or [])]


def explain(path: Path) -> dict[str, Any]:
    raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    lib = concepts()
    steps = [dict(s) for s in raw.get("explain") or []]
    if not steps:  # no hand-written steps yet: list what the rules use
        steps = [{"concept": cid, "role": "rule", "text": None} for cid in concepts_called(raw)]
    used = [s["concept"] for s in steps if s.get("concept") in lib]
    ex = examples()
    return {
        "spec": path.relative_to(ROOT).as_posix(),
        "name": raw.get("name", path.stem),
        "summary": raw.get("summary"),
        "written": bool(raw.get("explain")),
        "steps": steps,
        "concepts": {cid: {k: lib[cid].get(k) for k in ("name", "brief", "note", "sketch")} | {"example": ex.get(cid)}
                     for cid in dict.fromkeys(used)},
    }
