"""Apply the fixed design pass rule to s1_design.json and s2_design.json; write design_verdict.json.

  .venv/bin/python -I scripts/research/round9/crypto-statarb/verdict.py
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402

out = {}
for m in ("s1", "s2"):
    r = json.loads((lib.OUT / f"{m}_design.json").read_text())
    c = lib.design_checks(r)
    out[m] = {"checks": c, "pass": all(c.values()), "failed": [k for k, v in c.items() if not v]}
(lib.OUT / "design_verdict.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out))
