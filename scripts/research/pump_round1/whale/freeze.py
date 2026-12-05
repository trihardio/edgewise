"""Write a frozen finalist: finalists/<name>.yaml (DSL, loads in the app's spec loader) and its plain twin
finalists/<name>-plain.yaml, plus sha256 lines in finalists/SHA256.txt.

  .venv/bin/python -I scripts/research/pump_round1/whale/freeze.py <version id> <name>
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import engine_check as EC  # noqa: E402
import lib  # noqa: E402
import search as S  # noqa: E402

from edgewise.strategies.spec import load_spec  # noqa: E402

FIN = Path(__file__).resolve().parent / "finalists"


def write(v: dict, name: str, title: str, summary: str, hdr: str) -> Path:
    d = EC.spec_dict(v, title, summary)
    d["status"] = "research"
    f = FIN / f"{name}.yaml"
    f.write_text("\n".join(f"# {x}" for x in hdr.splitlines()) + "\n" + yaml.safe_dump(d, sort_keys=False, width=110))
    load_spec(f)   # must load in the app's loader (the new inputs are evaluated only at run time)
    return f


def main() -> None:
    vid, name = sys.argv[1], sys.argv[2]
    v = next(r["v"] for r in map(json.loads, open(lib.OUT / "versions.jsonl")) if r["id"] == vid)
    FIN.mkdir(exist_ok=True)
    hdr = (f"Pump round 1, whale search, version {vid}. Frozen before any holdout look.\n"
           f"Needs the new DSL inputs whale_ratio(), oi() (and retail_ratio() if used): see {name}.md.\n"
           "Signals on bar CLOSE, fill at NEXT bar's OPEN. Point-in-time universe: perp_members_9999 by entry month.")
    a = write(v, name, f"Whale {name}", "Pump round 1 whale finalist (research).", hdr)
    b = write(S.twin(v), f"{name}-plain", f"Whale {name} plain twin", "Same event and exits, no flow condition.",
              hdr + "\nPLAIN TWIN: the same rule and exits without the flow condition.")
    with open(FIN / "SHA256.txt", "a") as fh:
        for f in (a, b):
            fh.write(f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.name}\n")
    print(a.read_text()[:2500])


if __name__ == "__main__":
    main()
