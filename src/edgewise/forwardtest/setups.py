"""Which Screener setup a paper trade came from: the strategy, its conditions at entry and why it was graded as it was.

The forward-test brief (brief.py) needs this for every trade. There are three ways to know it, written in `how`:
- recorded: the order was placed from the Screener popup, so the row is saved with it.
- matched:  placed by hand, and a scan from the 6 hours before listed the same coin and side with the same stop (within
            0.2%). Two strategies rarely share a stop, so this is the row the trade was taken from.
- possible: the same coin and side was listed in those 6 hours with another stop. Shown, never counted as evidence.
Only scans that finished BEFORE the order count: a later scan cannot be why a trade was taken.

A setup whose strategy enters on a buy stop keeps `plan.entry_stop` (scan.evaluate): the broker reads the order from it.

A Screener limit plan (screener/limits.py) is recorded with `order: "limit"`, its own levels as the plan (so a late fill
is measured from the limit price) and when it runs out. The every-coin plans have no strategy file: their `spec` starts
with limits.SPEC.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import yaml

from edgewise.screener import limits, scan, today
from edgewise.strategies.spec import load_spec

ROOT = Path(__file__).resolve().parents[3]
SAME_STOP = 0.002
LOOKBACK = 6 * 3_600
KEEP = ("strategy", "spec", "tf", "strategy_grade", "grade", "risk", "rr", "fired", "met", "total", "missing", "flags",
        "why", "hold", "watch_only", "size_test")
PLAN = ("entry", "stop", "targets", "tps", "manage", "target_note", "entry_stop")
LIMIT = ("level", "zone", "expires", "size_pct", "cost_r", "thesis", "invalidation", "against")


def base(symbol: str) -> str:
    """The coin or stock whatever the venue and contract: BYBIT:LRCUSDT.P and BINANCE:LRCUSDT are both LRCUSDT."""
    return symbol.split(":")[-1].upper().removesuffix(".P")


# ── reading the scans ────────────────────────────────────────
def _runs(start: float, end: float) -> list[dict[str, Any]]:
    """Logged scans (screener/today.py) that finished between two times, newest first."""
    out = []
    for day in sorted({today.day_of(start), today.day_of(end)}):
        try:
            lines = (today.DIR / f"{day}.jsonl").read_text(encoding="utf-8").splitlines()
        except OSError:
            continue
        for ln in lines:
            try:
                r = json.loads(ln)
            except ValueError:
                continue  # a line cut by a crash
            if start <= r["t"] <= end:
                out.append(r)
    return sorted(out, key=lambda r: -r["t"])


def _full(run: dict[str, Any], row: dict[str, Any]) -> dict[str, Any]:
    """The scan's own row when its job file is still there: logs from before 2026-11-29 left out what was missing."""
    try:
        rows = ((scan.get(run.get("job_id") or "") or {}).get("result") or {}).get("rows") or []
    except scan.ScanError:
        rows = []
    return next((r for r in rows if all(r.get(k) == row.get(k) for k in ("symbol", "spec", "side"))), row)


# ── the record kept with a trade ─────────────────────────────
def _notes(path: Path, side: str) -> list[str | None]:
    """The comment after each entry rule in the strategy file ("- cisd_l > 0  # then delivery flipped up")."""
    text = path.read_text(encoding="utf-8")
    lines, node = text.splitlines(), yaml.compose(text)
    for key in (side, "rules"):
        node = next((v for k, v in getattr(node, "value", []) if k.value == key), None)
        if node is None:
            return []
    return [lines[n.end_mark.line][n.end_mark.column:].partition("#")[2].strip() or None for n in node.value]


def conditions(spec_path: str, side: str, missing: list[str] | None, total: int | None) -> list[dict[str, Any]] | None:
    """Every entry rule and confluence of the strategy with whether it held. None when that cannot be known: nothing
    says what was missing, or the file no longer has the conditions the scan read."""
    if missing is None:
        return None
    path = ROOT / spec_path
    try:
        part = getattr(load_spec(path), side)
        notes = _notes(path, side)
    except Exception:  # noqa: BLE001 - a strategy deleted or broken since: the trade keeps the rest of its record
        return None
    if part is None:
        return None
    out = [{"name": r, "note": notes[i] if i < len(notes) else None, "kind": "rule"} for i, r in enumerate(part.rules)]
    out += [{"name": c["name"], "note": None, "kind": "confluence"} for c in part.confluences]
    if len(out) != total or not set(missing) <= {c["name"] for c in out}:
        return None
    return [c | {"ok": c["name"] not in missing} for c in out]


def record(row: dict[str, Any], seen: float, kind: str | None, how: str, order: str = "market") -> dict[str, Any]:
    plan = row.get("plan") or {}
    if order == "limit":
        lim = plan["limit"]
        # the strategy's written exit steps quote its market entry, so they are left out
        return record({**row, "rr": lim["rr"], "plan": lim}, seen, kind, how) | {
            "order": order, **{k: lim.get(k) for k in LIMIT}}
    return {"how": how, "seen": seen, "kind": kind, **{k: row.get(k) for k in KEEP},
            "plan": {k: plan.get(k) for k in PLAN},
            "conditions": conditions(row["spec"], row["side"], row.get("missing"), row.get("total"))}


def find(symbol: str, side: str, stop: float, at: float) -> dict[str, Any] | None:
    """The setup a hand-placed trade was taken from, or None when no scan in the 6 hours before listed it."""
    near = None
    for run in _runs(at - LOOKBACK, at):
        for row in run.get("rows") or []:
            if row.get("side") != side or base(row["symbol"]) != base(symbol):
                continue
            theirs = (row.get("plan") or {}).get("stop")
            if theirs and abs(theirs / stop - 1) <= SAME_STOP:
                return record(_full(run, row), run["t"], run.get("kind"), "matched")
            near = near or (run, row)
    return record(_full(*near), near[0]["t"], near[0].get("kind"), "possible") if near else None


def rows_for(keys: list[dict[str, str]], job_id: str | None, now: float) -> list[dict[str, Any] | None]:
    """The scan row behind each {symbol, spec, side, order} the Screener popup sent: from the scan it shows (`job_id`),
    else the newest logged one. The plan always comes from here, never from the browser. None: no longer in the logs,
    or it has no limit plan. The every-coin plans are not logged: they come only from the scan on screen."""
    runs: list[dict[str, Any]] = []
    if job_id and (job := scan.get(job_id)) and (res := job.get("result")):
        rows, kind = list(res.get("rows") or []), str(job.get("kind"))
        if any(k["spec"].startswith(limits.SPEC) for k in keys):
            rows += [r for c in res.get("coins") or [] for s in ("long", "short") if (r := limits.row_for(c, s, kind))]
        runs.append({"t": job.get("updated") or job["started"], "kind": job.get("kind"), "rows": rows, "job_id": job_id})
    runs += _runs(now - today.KEEP_DAYS * 86_400, now)
    if job_id:  # the scan on screen first, even when the watch has finished a newer one since
        runs.sort(key=lambda r: r.get("job_id") != job_id)
    out: list[dict[str, Any] | None] = []
    for key in keys:
        order = key.get("order") or "market"
        hit = next(((run, r) for run in runs for r in run.get("rows") or []
                    if all(r.get(k) == key[k] for k in ("symbol", "spec", "side"))), None)
        row = hit and _full(*hit)
        # the every-coin plans have no market plan, so a market order for one is refused too
        if not hit or not row or not row["plan"].get("limit" if order == "limit" else "entry"):
            out.append(None)
            continue
        out.append({"symbol": key["symbol"], "side": key["side"],
                    "setup": record(row, hit[0]["t"], hit[0].get("kind"), "recorded", order)})
    return out
