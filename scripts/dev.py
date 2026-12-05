#!/usr/bin/env python3
"""Dev mode: watch the files you tweak and keep everything in sync while you work.

    make dev

On every save under agents/, workflows/, config/ and the vault's knowledge folders → validate + regenerate
Agent Map + Agent Canvas (a new note no agent reads shows up as a warning).
On every save under strategies/ → validate that strategy on synthetic data (fast, offline).
No dependencies; polls every second. Ctrl-C to stop.
"""

from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WATCH_FRAMEWORK = ["agents", "workflows", "config", "vault/10-Strategies", "vault/20-Markets", "vault/80-Data-Sources"]
WATCH_STRATEGIES = ["strategies"]
PY = sys.executable


def snapshot(dirs: list[str]) -> dict[Path, float]:
    out = {}
    for d in dirs:
        for p in (ROOT / d).rglob("*"):
            if p.is_file() and p.suffix in {".yaml", ".yml", ".md", ".json"}:
                out[p] = p.stat().st_mtime
    return out


def run(cmd: list[str]) -> None:
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, check=False,
                       env={"PYTHONPATH": str(ROOT / "src"), **__import__("os").environ})
    out = (r.stdout + r.stderr).strip().splitlines()
    print("   " + "\n   ".join(out[-6:]) if out else "   ok")


def main() -> None:
    fw, st = snapshot(WATCH_FRAMEWORK), snapshot(WATCH_STRATEGIES)
    print("Edgewise dev mode: watching agents/ workflows/ config/ strategies/  (Ctrl-C to stop)")
    run([PY, "scripts/agent_map.py"])
    run([PY, "scripts/agent_canvas.py"])
    while True:
        time.sleep(1)
        fw2, st2 = snapshot(WATCH_FRAMEWORK), snapshot(WATCH_STRATEGIES)
        if fw2 != fw:
            changed = {p for p in set(fw2) | set(fw) if fw2.get(p) != fw.get(p)}
            print(f"\n⟳ {', '.join(str(p.relative_to(ROOT)) for p in list(changed)[:3])}")
            run([PY, "scripts/agent_map.py"])
            run([PY, "scripts/agent_canvas.py"])
            fw = fw2
        if st2 != st:
            for p in {p for p in set(st2) if st2.get(p) != st.get(p)}:
                if p.suffix == ".yaml" and not p.name.startswith("_"):
                    print(f"\n⟳ {p.relative_to(ROOT)} → validate on synthetic data")
                    run([PY, "-m", "edgewise", "validate", str(p), "--symbol", "SYNTH:dev"])
            st = st2


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nbye")
