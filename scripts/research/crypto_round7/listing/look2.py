import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pandas as pd, lib
D = pd.DataFrame([json.loads(l) for l in open(lib.OUT / "gate_train.jsonl")])
D["g"] = D.gate.map(lambda g: "base" if g is None else f'{g["clock"]}-{g["op"]}-{g["N"]}-{int(g["perp"])}')
for p in ("v2","v3"):
    x = D[D.parent==p]
    print(p, "base:", x[x.g=="base"][["n","days","avg_r","win","t","r2x"]].to_dict("records"))
    print(x[x.g!="base"].sort_values("t",ascending=False).head(8)[["g","n","days","avg_r","win","t","r2x"]].to_string())
