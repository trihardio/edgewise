#!/usr/bin/env python3
"""Two big jobs at once on this Mac, across every Claude tab; the rest wait their turn. A job that is still small after
20 seconds gives its place back and runs on.

    .venv/bin/python scripts/heavy.py make batch s=strategies/x.yaml
    .venv/bin/python scripts/heavy.py sh -c 'cd scripts/research/round20 && ../../../.venv/bin/python fit.py'

With `--hook` it is the Claude Code PreToolUse hook (.claude/settings.local.json): it sends a heavy command that skipped
the queue back with the line to use instead. A hook failure never blocks a command.

Why two (measured 2026-12-23, M3 with 8 GB): four 700-900 MB jobs took 18-33 s one at a time, 17-20 s two at a time and
18-20 s three at a time with the most swapping. Jobs near 100 MB ran 2.7 times faster four at once, so they must not hold a
place: replayed on round 19 (48 agents), two places for every run over 20 s would have made 7.2 hours up to 10.5.
"""
from __future__ import annotations

import ctypes
import json
import os
import random
import re
import subprocess
import sys
import time
from collections.abc import Callable
from pathlib import Path
from typing import IO

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from lemma.core import fcntl_compat as fcntl

SLOTS = 2
LOCKS = ROOT / "data" / "cache" / "heavy"

HEAVY = re.compile(
    r"(?:^|[;&|(\n])\s*(?:\w+=\S*\s+|time\s+|nohup\s+|exec\s+)*"
    r"(?:\S*python[\d.]*\s+(?:-[uIBE]\s+)*(?:\S*scripts/research/\S+\.py"
    r"|-m\s+lemma\s+(?:batch|improve|breadth|brief-backtest)\b"
    r"|-m\s+pytest\b(?![^\n;&|]*tests/\w))"
    r"|make\s+(?:-\S+\s+)*(?:batch|improve|breadth|brief-backtest|test|ui-build)\b)")
# A script started from inside a research folder: `cd scripts/research/round19/x && ../../../../.venv/bin/python fit.py`.
# Agents also shorten the interpreter: `$P fit.py`, `py fit.py`.
SCRIPT = re.compile(r"""(?:python[\d.]*|\$\{?\w+\}?|(?<![\w./])py)["']?\s+(?:-W\s*\w+\s+|-\w+\s+)*["']?[^\s;|&<"']+\.py\b""")
QUEUED = re.compile(r"(?:^|[\s/])scripts/heavy\.py\b")  # not a round's own older heavy.py: its places are not shared

# Inline Python that touches research data may be large or a two-second peek (73% of 4,349 past runs took under 5 s), and
# the text cannot tell which. So it is held back only while the Mac already runs SLOTS big jobs.
INLINE = re.compile(r"python[\d.]*\s+(?:-[uIBE]\s+)*(?:-c\b|-(?=\s|$)|<<)")
DATA = re.compile(r"scripts[/.]research|read_parquet|ParquetFile|read_pickle|pickle\.load|np\.load\(|ProcessPool|multiprocessing"
                  r"|joblib|lightgbm|sklearn|xgboost|catboost|import torch")
BIG_MB = 400
HUGE_MB = 2000  # fills both places alone: a 3.7 GB job beside another one had the whole Mac swapping (2026-12-24)
SETTLE = 20  # seconds a job holds its place before its size decides
EARLY, EARLY_MB = 6, 150  # a download is still tiny after 6 s: it does not keep 30 waiting jobs back for 20
NOTICE = "notice.txt"  # in LOCKS: a line from the lead, shown to every job that starts (running agents take no messages)


def is_heavy(command: str, cwd: str = "") -> bool:
    if QUEUED.search(command):
        return False
    return bool(HEAVY.search(command) or ("scripts/research" in cwd + " " + command and SCRIPT.search(command)))


def may_be_big(command: str, python: bool = False) -> bool:
    return not QUEUED.search(command) and bool((python or INLINE.search(command)) and DATA.search(command))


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
    sizes = [size(int(r[0])) for r in rows if len(r) == 2 and ".venv/bin/python" in r[1]
             and "uvicorn" not in r[1] and "multiprocessing" not in r[1]]
    return sum((mb > BIG_MB) + (mb > HUGE_MB) for mb in sizes)


def tree_mb(root: int) -> float:
    """Memory of a process and everything it started."""
    listing = subprocess.run(["ps", "-axo", "pid=,ppid="], capture_output=True, text=True, timeout=5, check=False).stdout
    parent = {int(a): int(b) for a, b in (line.split() for line in listing.splitlines())}
    family = [root]
    for pid in family:  # grows while it is read
        family += [child for child, of in parent.items() if of == pid]
    return sum(map(footprint_mb, family))


def run(argv: list[str], slot: IO[str], settle: float = SETTLE) -> int:
    # The job inherits the lock, so a killed wrapper does not free the place while the job still runs.
    keep = {} if os.name == "nt" else {"pass_fds": (slot.fileno(),)}
    threads = {k: "2" for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "POLARS_MAX_THREADS")}  # leaves him half the cores
    job = subprocess.Popen(argv, env={**threads, **os.environ}, **keep)
    pause, limit = min(settle, EARLY), EARLY_MB
    while True:  # a job that starts big and shrinks gives its place back too: one held both places for 40 minutes
        try:
            return job.wait(pause)
        except subprocess.TimeoutExpired:
            if sys.platform == "darwin" and tree_mb(job.pid) < limit:
                fcntl.flock(slot, fcntl.LOCK_UN)  # if it grows later, big_jobs() counts it
                return job.wait()
            pause, limit = settle, BIG_MB


def hook() -> int:
    try:
        payload = json.load(sys.stdin)
        given = payload.get("tool_input") or {}
        command = given.get("command") or (given.get("code") if given.get("language") == "shell" else "") or ""
        python = given.get("language") == "python"
        heavy = is_heavy(command, payload.get("cwd") or "") or (may_be_big(given.get("code") or "" if python else command, python) and big_jobs() >= SLOTS)
    except (ValueError, AttributeError, TypeError):
        return 0
    if heavy:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse", "permissionDecision": "deny",
            "permissionDecisionReason": "Heavy job: this Mac runs two at a time across all tabs. Run the same command "
            "through the queue in Bash: `.venv/bin/python scripts/heavy.py <command>` (use `sh -c '...'` for a pipe or cd; "
            "`heavy.py .venv/bin/python - <<'EOF'` works), with run_in_background, because it may wait for its turn."}}))
    return 0


def take_slot(folder: Path = LOCKS, slots: int = SLOTS, wait: float = 5.0):
    """An open file that holds one slot until it is closed or this process ends, however it ends."""
    folder.mkdir(parents=True, exist_ok=True)
    told, since = False, time.monotonic()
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
        asks_more = 3 if time.monotonic() - since > 300 else 1  # who waited over 5 minutes goes first more often
        time.sleep(wait / asks_more * (0.5 + random.random()))  # each turn runs `ps`: 35 waiting jobs a second apart filled the Mac


def main(argv: list[str]) -> int:
    if argv == ["--hook"]:
        return hook()
    if not argv:
        print(__doc__)
        return 2
    if (LOCKS / NOTICE).exists():
        print((LOCKS / NOTICE).read_text(encoding="utf-8").strip(), file=sys.stderr, flush=True)
    slot = take_slot()
    if hasattr(os, "nice"):
        os.nice(10)  # the apps in front of Rassam get the processor first
    try:
        return run(argv, slot)
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
