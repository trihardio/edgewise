import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, pandas as pd
import lib, sim, val, json
L = lib.listings()
print(len(L), "spot pairs with a bar before 2024-07-01;", int(L.perp.notna().sum()), "with a USDT-M perp;", int(L.gone.sum()), "delisted (last bar before 2024-06-26) of which with perp", int((L.gone & L.perp.notna()).sum()))
print("first-bar range", L["first"].min().date(), L["first"].max().date())
print(lib.pit.sanity("1d", sorted(L.sym)).to_string())
# finalist extras: 3x costs, BTC regime split
P = sim.Panel()
v = next(r for r in map(json.loads, open(lib.OUT / "valS_stage.jsonl")) if r["id"] == "-1-11-12967-3")["v"]
for cm in (1.0, 2.0, 3.0, 4.0):
    r = val.run(P, v, cm)["r"]; print("cost x", cm, "n", len(r), "avg R", round(float(r.mean()), 4))
a = val.run(P, v); j = a["i"] - 1
for nm, m in (("BTC > 200d", P.X["b_up200"][j] == 1), ("BTC <= 200d", P.X["b_up200"][j] == 0)):
    print(nm, int(m.sum()), round(float(a["r"][m].mean()), 3) if m.sum() else None)
perpage = P.age_p[a["i"]]
print("trades with the perp younger than 5 days at entry:", int((perpage < 5).sum()), " listing lag spot->perp (days) median:", float(np.median(P.age[a["i"]] - perpage)))
