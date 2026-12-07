"""Freeze the design verdicts (UTC timestamp) before any 2024-07+ row is read: verdicts.json, and frozen-<name>.json
for each version that passed the design gate (the only ones that get a holdout look)."""
import json
from datetime import datetime, timezone

import lib  # noqa: F401
from lib import OUT

J = json.load(open(OUT / "design_cells.json"))
rows = J["a_cells"] + J["exits"]
CX = {}  # exit versions that passed all but the control: their own control run (ctrl_exit.py)
for f in OUT.glob("ctrl_exit_*_1.0.json"):
    c = json.load(open(f))
    for e, v in c.items():
        if isinstance(v, dict) and "ctrl_r_plan" in v:
            CX[(c["cell"], e)] = v
for r in J["exits"]:
    v = CX.get((r["cell"], r["exit"]))
    if r["kind"] == "swing" and r["side"] == "long" and v and r["gate"].get("ctrl") is None:
        r["ctrl_exit"] = v
        r["gate"]["ctrl"] = bool(v["real_r_plan"] > v["ctrl_r_plan"])
        r["gate"]["pass"] = all(x is True for k, x in r["gate"].items() if k != "pass")
seen, versions = set(), []
for r in rows:
    key = (r["kind"], r["side"], r["cell"], r["exit"])
    if key in seen:  # plain + prot appears in both lists: one version
        continue
    seen.add(key)
    versions.append({"kind": r["kind"], "side": r["side"], "cell": r["cell"], "exit": r["exit"], "pass": r["gate"]["pass"],
                     "fails": [k for k, v in r["gate"].items() if k != "pass" and v is not True],
                     "fills": r.get("fills"), "r_fill": r.get("r_fill"), "t_day": r.get("t_day")})
stamp = datetime.now(timezone.utc).isoformat()
passed = [v for v in versions if v["pass"]]
for v in passed:
    name = f"{v['kind']}-{v['side']}-{v['cell']}-{v['exit']}".replace("&", "+")
    (OUT / f"frozen-{name}.json").write_text(json.dumps({"frozen_utc": stamp, **v, "design": next(
        r for r in rows if (r["kind"], r["side"], r["cell"], r["exit"]) == (v["kind"], v["side"], v["cell"], v["exit"]))}, indent=1, default=float))
(OUT / "verdicts.json").write_text(json.dumps({"frozen_utc": stamp, "versions": len(versions), "passed": len(passed),
                                               "best_cell": J["best_cell"], "list": versions}, indent=1, default=float))
print(stamp, "versions", len(versions), "passed", len(passed))
