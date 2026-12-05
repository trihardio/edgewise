"""Training funnel per idea from versions.jsonl (for the report)."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib
V = [json.loads(x) for x in open(lib.OUT / "versions.jsonl")]
out = {}
for idea in ("P1", "P2", "P3"):
    F = [r for r in V if r["id"].startswith(idea + "-") and "-plain-" not in r["id"]]
    T = [r for r in V if r["id"].startswith(idea + "-plain-")]
    n30 = [r for r in F if r["train"]["n"] >= 30]
    out[idea] = {"flow_versions": len(F), "plain_twins": len(T), "n>=30": len(n30),
                 "n>=30 & r>0": sum(r["train"]["r"] > 0 for r in n30),
                 "n>=30 & t>=2": sum((r["train"].get("t") or 0) >= 2 for r in n30),
                 "n>=30 & beat twin": sum(r["train"]["r"] - (r["twin_train_r"] or 0) >= 0.05 for r in n30),
                 "pass_train": sum(bool(r.get("pass_train")) for r in F),
                 "max_train_n": max(r["train"]["n"] for r in F),
                 "twin_train_r_min_max": [round(min(r["train"]["r"] for r in T), 3), round(max(r["train"]["r"] for r in T), 3)],
                 "twin_train_n": sorted({r["train"]["n"] for r in T})}
out["total_versions"] = len(V)
(lib.OUT / "funnel.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out))
