from __future__ import annotations
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib, load_versions as LV
d = LV.load()
print("stage1 total", len(d), "| plain", int((~d.managed).sum()), "managed", int(d.managed.sum()))
g = d.groupby("fam").agg(n_versions=("r", "size"), tested_n60=("n", lambda x: int((x >= 60).sum())), r_med=("r", "median"), pass_train=("r", lambda x: 0))
scr = d[(d.n >= 100) & (d.days >= 40) & (d.r >= 0.10) & (d.r_x2 > 0.05) & (d.t >= 2.0) & (d.r_wo3cm > 0.03) & (d.yrs_pos >= d.yrs - 1)]
g["pass_train"] = scr.groupby("fam").size()
print(g.fillna(0).astype({"pass_train": int}).round(3).to_string())
print("screen pass total", len(scr), " by uni", scr.groupby("uni").size().to_dict())
nb = sum(len(json.loads(l)["nb"]) for l in open(lib.OUT / "plateau_stage2.jsonl"))
print("stage2 neighbour versions", nb)
val_nb = 0
for fn in ("validation.jsonl", "validation2.jsonl", "validation_base.jsonl"):
    for l in open(lib.OUT / fn):
        x = json.loads(l); val_nb += (x.get("nb") or {}).get("n", 0)
print("validation-look neighbour versions", val_nb)
sh = LV.load("versions_short.jsonl")
print("short versions", len(sh))
