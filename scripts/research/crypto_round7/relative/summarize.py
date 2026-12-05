import json, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib
src = sys.argv[1] if len(sys.argv) > 1 else "validation.jsonl"
rows = []
for ln in open(lib.OUT / src):
    d = json.loads(ln)
    if "val" not in d or d["val"].get("n", 0) == 0:
        continue
    s, v, tr = d["val"], d["v"], d["train_equiv"]
    by = s.get("by_year", {})
    rows.append({"id": d["id"], "fam": v["fam"], "side": v["side"], "uni": v["uni"], "trig": "+".join(c[0] for c in v["trig"]), "n": s["n"], "r": s["r"],
                 "win": s["win"], "be": s["be"], "t": s["t"], "per_yr": s["per_yr"], "yrs": {k: round(x[1], 2) for k, x in by.items()}, "yrs_pos": sum(1 for x in by.values() if x[1] > 0),
                 "r_x2": s.get("r_x2"), "wo3c": s.get("r_wo3c"), "wo3m": s.get("r_wo3m"), "tr_n": tr.get("n"), "tr_r": tr.get("r"), "tr_t": tr.get("t")})
d = pd.DataFrame(rows)
pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 40)
print(len(d), "with val trades")
print(d.groupby(["fam", "side"]).agg(n=("id", "size"), val_pos=("r", lambda x: int((x > 0).sum())), t25=("t", lambda x: int((x >= 2.5).sum())), med_r=("r", "median")).to_string())
ok = d[(d.n >= 100) & (d.t >= 2.5) & (d.r > 0) & (d.yrs_pos == d.yrs.map(len)) & (d.r_x2 > 0) & (d.wo3c > 0) & (d.wo3m > 0)]
print("survivors:", len(ok))
print(d.sort_values("t", ascending=False).head(25)[["id", "fam", "side", "uni", "trig", "n", "r", "win", "be", "t", "yrs", "r_x2", "wo3c", "wo3m", "tr_r", "tr_t"]].round(3).to_string())
