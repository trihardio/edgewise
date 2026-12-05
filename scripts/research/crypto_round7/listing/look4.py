import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pandas as pd, lib
R = [json.loads(l) for l in open(lib.OUT / sys.argv[1])]
print(len(R), "validated;", sum(r["cheap"] for r in R), "pass cheap;", sum(r.get("robust", False) for r in R), "robust;", sum(r.get("pass", False) for r in R), "pass random")
V = pd.DataFrame([{"id": r["id"], **{k: r["val"].get(k) for k in ("n","coins","avg_r","win","t","r2x","r_fund","years_ok")}, "tr_t": r["train"]["t"], "tr_r": r["train"]["avg_r"]} for r in R])
print(V[["n","avg_r","t","r2x"]].describe().round(3).T.to_string())
print("validation R positive:", int((V.avg_r>0).sum()), " t>=2:", int((V.t>=2).sum()), " t>=2.5:", int((V.t>=2.5).sum()))
print(V.sort_values("t", ascending=False).head(10).round(3).to_string())
for r in R:
    if r.get("robust"): print("ROBUST", r["id"], r["val"]["n"], r["val"]["avg_r"], r["val"]["t"], r.get("rand"), json.dumps(r["v"])[:200])
