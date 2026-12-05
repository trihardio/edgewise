import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib, engine_report as ER, checks, versions as V, numpy as np
cid = int(sys.argv[1]); src = sys.argv[2] if len(sys.argv) > 2 else "validation.jsonl"
v = None
for ln in open(lib.OUT / src):
    d = json.loads(ln)
    if d["id"] == cid:
        v = d["v"]; break
p = ER.write_spec(f"r7-rel-{cid}", v, "round 7 relative version", ["round 7 relative search"])
print(p.read_text())
res, oos = ER.engine_val(p, v, 3)
res.pop("years", None)
print({k: res.get(k) for k in ("engine_n", "engine_r", "trades", "exp_r", "pf", "win_pct", "x2_r", "demo_pct", "demo_dd", "demo_taken", "demo_skipped", "avg_pct", "per_year", "grade", "score", "coins")})
P = V.panel()
tr, m = checks.trades_in(P, v, "val")
print("sim n", int(m.sum()), "sim r", float(tr["r"][m].mean()))
