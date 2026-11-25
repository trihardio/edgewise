#!/usr/bin/env python3
"""Claude Code PostToolUse hook: keep the agents wired to the vault's market knowledge.

Runs after Write / Edit / MultiEdit (configured in .claude/settings.local.json, so bot runs, which load project
settings only, never trigger it). When the edited file is a market-knowledge note (registry.KNOWLEDGE_GLOBS, or a
study in 40-Backtests), it regenerates the Agent Map and the Agent Canvas, then:
  - the note is read by no agent  -> tells Claude to wire it (knowledge: / tools notes:), with the families it fits;
  - the note is Market Theories   -> tells Claude to re-check the `use` of any belief whose status changed;
  - otherwise                     -> silent.
Reads the hook JSON on stdin; prints hook JSON or nothing. Never blocks the edit.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except ValueError:
        return 0
    raw = (payload.get("tool_input") or {}).get("file_path") or (payload.get("tool_response") or {}).get("filePath")
    if not raw:
        return 0
    path = Path(raw).resolve()
    if path.suffix != ".md" or ROOT / "vault" not in path.parents:
        return 0

    from edgewise.core.registry import KNOWLEDGE_USES, Registry, knowledge_family

    reg = Registry.load(ROOT)
    knowledge = {p.resolve() for p in reg.market_knowledge()}
    if path not in knowledge:
        return 0
    for script in ("agent_map.py", "agent_canvas.py"):  # keep the map and canvas current with the vault
        subprocess.run([sys.executable, str(ROOT / "scripts" / script)], cwd=ROOT, capture_output=True, timeout=120, check=False)

    users = reg.knowledge_users().get(path.stem.lower(), [])
    rel = path.relative_to(ROOT)
    if not users:
        msg = (f"New market knowledge [[{path.stem}]] ({rel}, family '{knowledge_family(path)}') is read by no agent. "
               "Wire it now (Rassam's standing rule: the workflow map grows with the knowledge): add it to the "
               "`knowledge:` of every bot or subagent that should use it, under the right use ("
               + "; ".join(f"{u}: {d}" for u, d in KNOWLEDGE_USES.items())
               + "). If code computes it, also add it to that tool's `notes:` in config/tools.yaml and give the tool to "
               "those agents. A note with no measured edge goes under context, never as a reason to enter. Then run "
               "`make map` (0 errors, no 'market knowledge no agent reads' warning) and say in the reply which agents now read it.")
    elif path.stem == "Market Theories":
        msg = ("Market Theories changed. If a belief's status moved (dropped, on trial, confirmation), update the `use` "
               "of its note in the agents' `knowledge:` (a note with no measured edge stays `context`), then `make map`.")
    else:
        return 0
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": msg}}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
