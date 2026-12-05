import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, pandas as pd
import lib, sim, val, space
P = sim.Panel()
R = {json.loads(l)["id"]: json.loads(l) for l in open(lib.OUT / "valS_stage.jsonl")}
r = R["-1-11-12967-3"]
v = r["v"]
print(json.dumps(r["val"]), json.dumps(r["nb"]), json.dumps(r["wo"]), json.dumps(r["rand"]))
for k, m in enumerate(space.MANAGED):
    vv = {**v, "man": m}
    s = val.summary(P, vv)
    print("managed", k, {x: s.get(x) for x in ("n","avg_r","win","be_win","t","r2x","r_fund")}, s.get("by_year"))
vp = {**v, "clock": "perp"}
for k, m in enumerate(space.MANAGED[:1] + [space.MANAGED[3]]):
    s = val.summary(P, {**vp, "man": m}); print("perp clock", k, {x: s.get(x) for x in ("n","avg_r","win","t","r2x","r_fund")}, s.get("by_year"))
# training of the same
import search
s = search.score(P, v, "train"); print("train", {x: s.get(x) for x in ("n","avg_r","win","t","r2x","r_fund")}, s.get("by_year"))
# neighbour detail
for nb in val.neighbors(v):
    q = val.run(P, nb)["r"]; print("nb", {k: nb[k] for k in ("a","w","hold","stop","tgt")}, len(q), round(q.mean(),3))
