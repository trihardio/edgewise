"""Write FREEZE.md: v0..v5 of each strategy (the version in force after each pass), the sha256 of that JSON block, and
the sha256 of every code file the validation read uses. Run once, after pass 5 of both strategies, before validate.py."""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone

import pandas as pd

import lib

assert not (lib.HERE / "FREEZE.md").exists(), "FREEZE.md already written"
st = json.loads((lib.HERE / "state.json").read_text())
vc = pd.read_csv(lib.HERE / "versions.csv")
spec_of = {r.version: json.loads(r.spec) for r in vc.drop_duplicates("version").itertuples()}
fz = {}
for s in ("x1", "x2"):
    h = st[s]["history"]
    assert [x["pass"] for x in h] == [1, 2, 3, 4, 5], h
    out = {"v0": spec_of[f"{s.upper()}-v0"]}
    for x in h:
        name = x["version"]
        out[f"v{x['pass']}"] = st[s]["current"] if name == st[s]["current"]["name"] else spec_of[name]
    fz[s] = out
block = json.dumps(fz, indent=1, sort_keys=True)
digest = hashlib.sha256(block.encode()).hexdigest()
files = ["lib.py", "x1.py", "x2.py", "core.py", "gates.py", "params.py", "listing.py", "passrun.py", "validate.py"]
fh = {f: hashlib.sha256((lib.HERE / f).read_bytes()).hexdigest() for f in files}
now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
txt = [f"# FREEZE (written {now}, before the one validation read)", "",
       "v0..v5 = the version in force after each pass (a pass that did not count keeps its parent).", "",
       "```json", block, "```", "", f"sha256 of the JSON block: `{digest}`", "", "Code files (sha256):", ""]
txt += [f"- `{f}` {h}" for f, h in fh.items()]
(lib.HERE / "FREEZE.md").write_text("\n".join(txt) + "\n", encoding="utf-8")
print(digest, {s: {k: v["name"] for k, v in fz[s].items()} for s in fz})
