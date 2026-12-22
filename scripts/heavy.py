#!/usr/bin/env python3
"""Two heavy jobs at once on this Mac, across every Claude tab; the rest wait their turn.

    .venv/bin/python scripts/heavy.py make batch s=strategies/x.yaml
    .venv/bin/python scripts/heavy.py sh -c 'cd scripts/research/round20 && ../../../.venv/bin/python fit.py'

With `--hook` it is the Claude Code PreToolUse hook (.claude/settings.local.json): it sends a heavy command that skipped
the queue back with the line to use instead. A hook failure never blocks a command.

Why two (measured 2026-12-23, M3 with 8 GB): four 700-900 MB jobs took 18-33 s one at a time, 17-20 s two at a time and
18-20 s three at a time with the most swapping. Jobs near 100 MB ran 2.7 times faster four at once, so they skip this.
"""
from __future__ import annotations

import ctypes
import json
import os
import re
import subprocess
import sys
import time
from collections.abc import Callable
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from edgewise.core import fcntl_compat as fcntl

SLOTS = 2
LOCKS = ROOT / "data" / "cache" / "heavy"

HEAVY = re.compile(
    r"(?:^|[;&|(\n])\s*(?:\w+=\S*\s+|time\s+|nohup\s+|exec\s+)*"
    r"(?:\S*python[\d.]*\s+(?:-[uIBE]\s+)*(?:\S*scripts/research/\S+\.py"
    r"|-m\s+edgewise\s+(?:batch|improve|breadth|brief-backtest)\b"
    r"|-m\s+pytest\b(?![^\n;&|]*tests/\w))"
    r"|make\s+(?:-\S+\s+)*(?:batch|improve|breadth|brief-backtest|test|ui-build)\b)")

# Inline Python that touches research data may be large or a two-second peek (73% of 4,349 past runs took under 5 s), and
# the text cannot tell which. So it is held back only while the Mac already runs SLOTS big jobs.
INLINE = re.compile(r"python[\d.]*\s+(?:-[uIBE]\s+)*(?:-c\b|-(?=\s|$)|<<)")
DATA = re.compile(r"scripts[/.]research|read_parquet|ParquetFile|read_pickle|pickle\.load|np\.load\(|ProcessPool|multiprocessing"
                  r"|joblib|lightgbm|sklearn|xgboost|catboost|import torch")
BIG_MB = 400


def is_heavy(command: str) -> bool:
    return "heavy.py" not in command and bool(HEAVY.search(command))


def may_be_big(command: str, python: bool = False) -> bool:
    return "heavy.py" not in command and bool((python or INLINE.search(command)) and DATA.search(command))


def footprint_mb(pid: int) -> float:
    """Memory a process holds, compressed and swapped parts included. `ps` leaves those out: it showed 37 MB for a 450 MB
    job on 2026-12-23. 0 when unknown, and on anything but a Mac."""
    if sys.platform != "darwin":
        return 0
    info = (ctypes.c_uint64 * 12)()  # rusage_info_v0: a 16-byte id, then counters; the footprint is at byte 72
    return info[9] / 1048576 if ctypes.CDLL(None).proc_pid_rusage(pid, 0, ctypes.byref(info)) == 0 else 0


def big_jobs(listing: str | None = None, size: Callable[[int], float] = footprint_mb) -> int:
    """This project's Python processes above BIG_MB, queued or not. The app's own (uvicorn, its workers) do not count."""
    if listing is None:
        try:
            listing = subprocess.run(["ps", "-axww", "-o", "pid=,command="], capture_output=True, text=True, timeout=5,
                                     check=False).stdout
        except (OSError, subprocess.SubprocessError):  # Windows has no ps
            return 0
    rows = [line.split(None, 1) for line in listing.splitlines()]
    return sum(size(int(r[0])) > BIG_MB for r in rows if len(r) == 2 and ".venv/bin/python" in r[1]
               and "uvicorn" not in r[1] and "multiprocessing" not in r[1])


def hook() -> int:
    try:
        given = json.load(sys.stdin).get("tool_input") or {}
        command = given.get("command") or (given.get("code") if given.get("language") == "shell" else "") or ""
        python = given.get("language") == "python"
        heavy = is_heavy(command) or (may_be_big(given.get("code") or "" if python else command, python) and big_jobs() >= SLOTS)
    except (ValueError, AttributeError, TypeError):
        return 0
    if heavy:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse", "permissionDecision": "deny",
            "permissionDecisionReason": "Heavy job: this Mac runs two at a time across all tabs. Run the same command "
            "through the queue in Bash: `.venv/bin/python scripts/heavy.py <command>` (use `sh -c '...'` for a pipe or cd; "
            "`heavy.py .venv/bin/python - <<'EOF'` works), with run_in_background, because it may wait for its turn."}}))
    return 0


def take_slot(folder: Path = LOCKS, slots: int = SLOTS, wait: float = 1.0):
    """An open file that holds one slot until it is closed or this process ends, however it ends."""
    folder.mkdir(parents=True, exist_ok=True)
    told = False
    while True:
        for i in range(slots if big_jobs() < slots else 0):
            fh = open(folder / f"{i}.lock", "a", encoding="utf-8")  # noqa: SIM115 (kept open: closing it frees the slot)
            try:
                fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
                return fh
            except OSError:
                fh.close()
        if not told:
            print(f"heavy: {slots} jobs are running, waiting for a turn", file=sys.stderr, flush=True)
            told = True
        time.sleep(wait)


def main(argv: list[str]) -> int:
    if argv == ["--hook"]:
        return hook()
    if not argv:
        print(__doc__)
        return 2
    slot = take_slot()
    if hasattr(os, "nice"):
        os.nice(10)  # the apps in front of Rassam get the processor first
    # The job inherits the lock, so a killed wrapper does not free the slot while the job still runs.
    keep = {} if os.name == "nt" else {"pass_fds": (slot.fileno(),)}
    try:
        return subprocess.run(argv, check=False, **keep).returncode
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
