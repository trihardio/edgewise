import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, pandas as pd
import lib, sim, val
P = sim.Panel()
v = next(r for r in map(json.loads, open(lib.OUT / "valS_stage.jsonl")) if r["id"] == "-1-11-12967-3")["v"]
a = val.run(P, v)
for sd in (2, 3, 4):
    print("random seed", sd, val.random_checks(P, v, 200, seed=sd, base=a))
r = np.sort(a["r"])[::-1]
print("top5 trades share of total R", round(float(r[:5].sum() / r.sum()), 3), " best", r[:3].round(2), " worst", r[-3:].round(2), " median", round(float(np.median(r)), 3))
print("sd of R", round(float(r.std()), 3))
q = pd.DataFrame({"m": P.month[a["i"]], "r": a["r"]}).groupby("m").r.agg(["size", "mean"]).round(3)
print(q.T.to_string())
