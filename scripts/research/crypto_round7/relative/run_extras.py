import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib, extras, versions as V
P = V.panel()
res = {}
for cid, src in ((55980, "validation.jsonl"), (1013658, "validation_all.jsonl")):
    v = next(json.loads(ln)["v"] for ln in open(lib.OUT / src) if json.loads(ln)["id"] == cid)
    print(cid, "selfcheck max|dR| (plain entry vs sim)", extras.selfcheck(P, v), flush=True)
    out = extras.variants(P, v, "val")
    res[cid] = out
    for k, x in out.items():
        print(" ", k, {a: (round(b, 3) if isinstance(b, float) else b) for a, b in x.items()}, flush=True)
(lib.OUT / "extras_validation.json").write_text(json.dumps(res, indent=1, default=float))
