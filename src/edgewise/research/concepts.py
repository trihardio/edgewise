"""Concept spine: one join between the concept library, the strategies and what was measured (no AI, no network).

Three things already name the same ideas and did not meet: `config/concepts.yaml` (the idea, its DSL functions, its
vault note), the strategy files (which ideas their rules call) and the strategy grades (what those rules earned
out-of-sample). This module joins them on the concept id:

    uses(raw)            concept ids one strategy file uses (its `explain:` steps plus the DSL its rules call)
    track(market)        per concept: every strategy of that market that uses it, with status and grade
    readings(df)         per concept: which of its `read:` states hold on the last bar of `df`
    table(df, market)    the two joined, plus what the vault measured in that market: the analysis pages' section
    audit()              per strategy: its concepts, and any the vault measured as failing in the strategy's market

`read:` lives in config/concepts.yaml. What was measured lives in config/evidence.yaml: one row per result a concept
note states, quoted word for word (tests/test_concepts.py checks the quote is in the note), so a verdict cannot drift
from what was written down. A row names the library concepts it is about, if any; the rest are listed per market
(`measured`). A concept with no row for a market shows its strategies' grades only: nothing is inferred.

Readings use the bars they are given. Pass closed bars only: every detector reads the past (their causality tests are
in tests/test_strategy_engine.py), so the last row is the last closed bar's reading.
"""

from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path
from typing import Any

import pandas as pd
import yaml

from edgewise.strategies import explain
from edgewise.strategies.expr import Evaluator, ExprError

ROOT = explain.ROOT
VERDICTS = ("holds", "fails", "mixed", "untested")
MARKETS = ("idx", "crypto", "us", "forex", "commodity")
GRADES = "ABCDF"
DEAD = ("rejected", "retired")
_LINK = re.compile(r"\[\[([^\]|#]+)")


def uses(raw: dict[str, Any]) -> list[str]:
    """Concept ids this strategy file uses, in library order: named in its `explain:` steps, or called by its rules
    (`dsl:`), or called through a function listed under `also:` (ideas a strategy uses without a teaching step)."""
    lib = explain.concepts()
    calls = explain.dsl_calls(raw)
    named = {s.get("concept") for s in raw.get("explain") or []}
    return [cid for cid, c in lib.items()
            if cid in named or calls & (set(c.get("dsl") or []) | set(c.get("also") or []))]


def _specs() -> list[tuple[str, dict[str, Any]]]:
    out = []
    for p in sorted((ROOT / "strategies").glob("*.yaml")):
        if not p.name.startswith("_"):
            out.append((p.relative_to(ROOT).as_posix(), yaml.safe_load(p.read_text(encoding="utf-8")) or {}))
    return out


def _grades(grades: list[dict[str, Any]] | None) -> dict[str, dict[str, Any]]:
    if grades is None:
        from edgewise.backtest import grade as grademod
        grades = grademod.strategy_grades()
    return {g["spec"]: g for g in grades}


def track(market: str, grades: list[dict[str, Any]] | None = None) -> dict[str, list[dict[str, Any]]]:
    """Per concept id: the strategies of `market` that use it, best grade first. Rejected and retired strategies stay
    in (a failed test is the measurement); an `idea` has no test and is left out."""
    by_spec = _grades(grades)
    out: dict[str, list[dict[str, Any]]] = {}
    for spec, raw in _specs():
        if raw.get("market") != market or raw.get("status") == "idea":
            continue
        g = by_spec.get(spec)
        best = g["results"][0] if g and g.get("results") else {}
        row = {"spec": spec, "name": raw.get("name", Path(spec).stem), "status": raw.get("status"),
               "grade": g["grade"] if g else None, "oos_trades": best.get("trades"),
               "oos_expectancy_r": best.get("expectancy_r"), "tested_on": best.get("symbol")}
        for cid in uses(raw):
            out.setdefault(cid, []).append(row)
    for rows in out.values():
        rows.sort(key=lambda r: (GRADES.index(r["grade"]) if r["grade"] else len(GRADES), r["name"]))
    return out


def readings(df: pd.DataFrame, market: str) -> dict[str, list[dict[str, Any]]]:
    """Per concept id with a `read:` list: each state and whether it holds on the last row of `df` (`on` is None, with
    the reason, when the detector cannot run on these bars). A concept limited by `markets:` is skipped elsewhere."""
    ev = Evaluator(df)
    out: dict[str, list[dict[str, Any]]] = {}
    for cid, c in explain.concepts().items():
        if not c.get("read") or (c.get("markets") and market not in c["markets"]):
            continue
        rows = []
        for r in c["read"]:
            row: dict[str, Any] = {"state": r["state"], "side": r.get("side"), "on": None}
            try:
                hit = ev.eval(r["expr"])
                last = hit.iloc[-1] if isinstance(hit, pd.Series) else hit
                row["on"] = None if pd.isna(last) else bool(last)
                if row["on"] is None:
                    row["why"] = "not enough bars, or no data for this bar"
            except ExprError as e:
                row["why"] = str(e)[:160]
            rows.append(row)
        out[cid] = rows
    return out


@lru_cache(maxsize=1)
def evidence_rows() -> tuple[dict[str, Any], ...]:
    """Every row of config/evidence.yaml, as written."""
    raw = yaml.safe_load((ROOT / "config" / "evidence.yaml").read_text(encoding="utf-8")) or {}
    return tuple(raw.get("evidence") or [])


def _row(e: dict[str, Any]) -> dict[str, Any]:
    """One result for a page: `source` is the vault note that holds the quote."""
    return {"verdict": e["verdict"], "note": e["note"], "quote": e["quote"],
            "basis": e.get("basis", "measured"), "source": e.get("in") or e["note"]}


def evidence(cid: str, market: str) -> dict[str, Any] | None:
    """What the vault notes state for this concept in this market. Several results: one verdict when they agree
    (an "untested" row does not outvote a tested one), otherwise "mixed". `rows` keeps every quote."""
    rows = [_row(e) for e in evidence_rows() if e["market"] == market and cid in (e.get("concepts") or [])]
    if not rows:
        return None
    said = {r["verdict"] for r in rows if r["verdict"] != "untested"} or {"untested"}
    verdict = next(iter(said)) if len(said) == 1 else "mixed"
    lead = next((r for r in rows if r["verdict"] == verdict), rows[0])
    return {**lead, "verdict": verdict, "rows": rows}


def measured(market: str) -> list[dict[str, Any]]:
    """Results for this market that are about no library concept (anomalies, macro, exits, sizing): the same quoted
    rows, for the pages' "Also measured in this market" list and the bots' packs."""
    return [_row(e) for e in evidence_rows() if e["market"] == market and not e.get("concepts")]


def table(df: pd.DataFrame | None, market: str, fired: set[str] | None = None,
          grades: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    """The analysis pages' "Concepts" section: one row per library concept that has a reading on these bars, a
    strategy in this market, or evidence for it. `fired`: spec paths that fired on this symbol's last bar."""
    lib = explain.concepts()
    tr = track(market, grades)
    rd = readings(df, market) if df is not None and len(df) else {}
    rows = []
    for cid, c in lib.items():
        if c.get("markets") and market not in c["markets"]:
            continue
        strategies = [{**s, "fired": s["spec"] in fired if fired is not None else None} for s in tr.get(cid, [])]
        ev = evidence(cid, market)
        states = rd.get(cid, [])
        if not (strategies or ev or states):
            continue
        # a retired or rejected strategy keeps the grade of its best single test: it is the record, not backing
        live = [s for s in strategies if s["status"] not in DEAD]
        graded = [s["grade"] for s in live if s["grade"]]
        rows.append({"id": cid, "name": c["name"], "note": c.get("note"), "states": states,
                     "active": [s["state"] for s in states if s["on"]],
                     "sides": sorted({s["side"] for s in states if s["on"] and s["side"]}), "evidence": ev,
                     "strategies": strategies, "live": len(live), "dropped": len(strategies) - len(live),
                     "best_grade": min(graded, key=GRADES.index) if graded else None})
    on = [r for r in rows if r["active"]]
    failed = [r for r in on if (r["evidence"] or {}).get("verdict") == "fails"]
    backed = [r for r in on if r["best_grade"] in ("A", "B", "C") or (r["evidence"] or {}).get("verdict") == "holds"]
    read = sum(1 for r in rows if r["states"])

    def named(rs: list[dict[str, Any]]) -> str:  # the side matters: low breadth "holding" is a reason not to buy
        return ", ".join(f"{r['name']} ({' and '.join(r['sides']) or 'no'} side)" for r in rs)

    n = {k: sum(1 for r in on if k in r["sides"]) for k in ("long", "short")}
    head = (f"{len(on)} of {read} ideas read true on the last closed bar: {n['long']} on the long side, {n['short']} on "
            f"the short side, {sum(1 for r in on if not r['sides'])} with no side."
            + (f" Backed by a test here (a strategy still running, graded C or better, uses it, or its note says it holds): {named(backed)}."
               if backed else "")
            + (f" Measured as failing here: {named(failed)}." if failed else "")) if read else None
    return {"market": market, "rows": rows, "headline": head,
            # for the page's "What's wrong": an idea that reads true and is written down as failing in this market
            "warnings": [f"{r['name']} reads true ({r['active'][0]}), but it is measured as failing here: "
                         f"\"{r['evidence']['quote']}\" (vault: {r['evidence']['source']})." for r in failed],
            "also": measured(market),
            "counts": {"concepts": len(rows), "active": len(on),
                       "active_failed": len(failed), "active_backed": len(backed)},
            "note": ("Each idea's reading on the last closed bar, beside what Edgewise measured for it in this market: "
                     "a quoted result from its vault note where one exists, and the grades of the strategies that use "
                     "it (the best grade counts strategies still running; retired and rejected ones are listed as "
                     "dropped). Two notes that disagree read as mixed. A reading is a fact about the bars, not a "
                     "signal.")}


def note_path(name: str) -> Path:
    return ROOT / "vault" / "10-Strategies" / "Strategies" / f"{name}.md"


def _note_links(spec_note: str | None) -> set[str] | None:
    """Wikilinks in the strategy's vault note, or None when it has no note."""
    if not spec_note:
        return None
    name = str(spec_note).strip().removeprefix("[[").removesuffix("]]").split("|")[0]  # written as "[[Note Name]]"
    p = note_path(name)
    return {m.strip() for m in _LINK.findall(p.read_text(encoding="utf-8"))} if p.exists() else None


def audit(grades: list[dict[str, Any]] | None = None) -> list[dict[str, Any]]:
    """Every strategy against the library: the concepts it uses, those whose evidence says "fails" in its market
    (`conflicts`), and the concept notes its own vault note does not link (`unlinked`). Flags only: no rule changes."""
    lib = explain.concepts()
    by_spec = _grades(grades)
    out = []
    for spec, raw in _specs():
        market = str(raw.get("market") or "")
        cids = uses(raw)
        conflicts = [{"concept": cid, "name": lib[cid]["name"], **ev} for cid in cids
                     if (ev := evidence(cid, market)) and ev["verdict"] == "fails"]
        links = _note_links(raw.get("spec_note"))
        notes = list(dict.fromkeys(lib[cid]["note"] for cid in cids if lib[cid].get("note")))
        out.append({"spec": spec, "name": raw.get("name", Path(spec).stem), "market": market,
                    "status": raw.get("status"), "grade": (by_spec.get(spec) or {}).get("grade"),
                    "concepts": cids, "conflicts": conflicts, "has_note": links is not None,
                    "unlinked": [] if links is None else [n for n in notes if n not in links]})
    return out


def link_notes(today: str) -> list[str]:
    """Append a dated "Concepts used" section to each strategy note that does not yet link the concept notes its
    rules use, with any conflict the audit found. Adds text only; nothing already in a note is changed."""
    by_note: dict[Path, list[dict[str, Any]]] = {}
    specs = dict(_specs())
    for r in audit(grades=[]):
        if r["has_note"] and (r["unlinked"] or r["conflicts"]):
            name = str(specs[r["spec"]]["spec_note"]).strip().removeprefix("[[").removesuffix("]]").split("|")[0]
            by_note.setdefault(note_path(name), []).append(r)
    done = []
    for p, rows in by_note.items():
        text = p.read_text(encoding="utf-8")
        head = f"## Concepts used (linked {today})"
        if head in text or not any(r["unlinked"] for r in rows):
            continue
        lines = [head, ("From the rules' DSL calls, joined to the concept library (`config/concepts.yaml`, "
                        "`python -m edgewise concepts`).")]
        for r in rows:
            if r["unlinked"]:
                lines.append(f"- `{r['spec']}`: " + " · ".join(f"[[{n}]]" for n in r["unlinked"]))
            lines += [f"  - Flag: {c['name']} is measured as failing in this market: \"{c['quote']}\" ([[{c['source']}]])"
                      for c in r["conflicts"]]
        p.write_text(text.rstrip("\n") + "\n\n" + "\n".join(lines) + "\n", encoding="utf-8")
        done.append(p.name)
    return done
