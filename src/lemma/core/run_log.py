"""Every question sent to a bot, with its answer: one JSON file per run in `logs/runs/`. The Desk's history reads them.

A live run is written when it starts and again when it ends, so a stopped, failed or cut-off run keeps its question.
Files from before 2026-12-24 have no `status`: they were written only once an answer had arrived."""
from __future__ import annotations

import json
import os
import re
import tempfile
from collections.abc import Container
from datetime import datetime
from functools import lru_cache
from pathlib import Path
from typing import Any

LONGEST_S = 1900  # a run is stopped after 30 minutes, and its data pack comes before that
CUT = "The app was closed or reloaded before the bot answered."
_ID = re.compile(r"[\w-]{1,120}")
# what the app puts before his own words: Pip's earlier turns, and the scope of a News Desk question
_EARLIER = re.compile(r"\AEarlier in this chat:\n.*\n\nNew question: ", re.DOTALL)
_SCOPE = re.compile(r"\ANews research, scope: .{1,80}?, lookback \d+ ?\w+\. ")


def write(path: Path, rec: dict[str, Any]) -> None:
    """Replaces the file in one step, so a reader never meets half a file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(rec, f, indent=2, default=str)
    os.replace(tmp, path)


def question(task: str) -> str:
    """What was asked, without Pip's earlier turns. The News Desk's scope stays: asking it again needs the symbol."""
    return _EARLIER.sub("", task).strip()


def _seconds(path: Path, d: dict[str, Any], out: dict[str, Any]) -> float:
    """How long the answer took. Files from before 2026-12-25 hold Claude Code's own figure only, which is its last turn when helpers
    worked in the background (56 s for 12 minutes): then the time the file was finished counts, unless it was touched much later."""
    if d.get("seconds") is not None:
        return float(d["seconds"])
    said = (out.get("duration_ms") or 0) / 1000
    whole = path.stat().st_mtime - datetime.fromisoformat(d["started"]).timestamp()
    return round(whole if said and said < whole <= LONGEST_S else said, 1)


def _full(path: Path) -> dict[str, Any] | None:
    try:
        d = json.loads(path.read_text(encoding="utf-8"))
        out = d.get("output") if isinstance(d.get("output"), dict) else {}
        answer = str(out.get("result") or "")
        status = d.get("status") or ("done" if d.get("returncode") == 0 and answer and not out.get("is_error") else "error")
        return {"id": path.stem, "run_id": d.get("run_id"), "bot": str(d["bot"]), "question": question(str(d["task"])),
                "started": datetime.fromisoformat(d["started"]).timestamp(), "status": status,
                "duration_s": _seconds(path, d, out), "error": d.get("error"),
                "result": answer if status == "done" else None}
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return None  # not a run file, or damaged: the rest of the history still shows


@lru_cache(maxsize=4096)
def _row(path: str, mtime_ns: int) -> dict[str, Any] | None:
    """One line of the list. A finished file never changes, so each is read once."""
    rec = _full(Path(path))
    return rec and {**{k: v for k, v in rec.items() if k not in ("result", "error")}, "question": _SCOPE.sub("", rec["question"])[:300]}


def _settle(rec: dict[str, Any], live: Container[str]) -> dict[str, Any]:
    """A run marked running that is not live was cut off (the backend stopped under it)."""
    return {**rec, "status": "cut"} if rec["status"] == "running" and rec["run_id"] not in live else rec


def listing(folder: Path, live: Container[str], limit: int = 300) -> list[dict[str, Any]]:
    """The newest runs first, without their answers."""
    rows = []
    for p in sorted(folder.glob("*.json"), reverse=True)[:limit]:  # the names start with the UTC time
        try:
            row = _row(str(p), p.stat().st_mtime_ns)
        except OSError:
            continue
        if row:
            rows.append(_settle(row, live))
    return rows


def read(folder: Path, run: str, live: Container[str]) -> dict[str, Any] | None:
    """One run with its answer, or None."""
    rec = _full(folder / f"{run}.json") if _ID.fullmatch(run) else None
    if rec is None:
        return None
    rec = _settle(rec, live)
    return {**rec, "error": CUT if rec["status"] == "cut" else rec["error"]}
