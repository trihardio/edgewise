"""Step 4: reconcile my F2 replication with round 13's p2_trades.parquet on DESIGN-period entries only (<= 2022-06-30);
round 13's validation-period rows are filtered out on load and never printed."""
import sys, json
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import core
r13 = pd.read_parquet(core.ROOT / "data/results/research/idx_round13/w5_minutes/p2_trades.parquet")
r13 = r13[(r13.date <= core.DESIGN_END) & r13.cell.isin(["F2_m1_all", "F2_m3_all"])].copy()
me = pd.read_parquet(core.WORK / "r13_f2.parquet")
me = me[me.date <= core.DESIGN_END]
out = {}
for m in (1, 3):
    a = r13[r13.cell == f"F2_m{m}_all"].set_index(["code", "date"])
    b = me[me.m == m].set_index(["code", "date"])
    j = a.join(b, how="outer", lsuffix="_r13", rsuffix="_me")
    both = j.dropna(subset=["R_r13", "R_me"])
    out[f"m{m}"] = {"r13_n": len(a), "me_n": len(b), "both": len(both), "only_r13": int(j.R_me.isna().sum()),
                    "only_me": int(j.R_r13.isna().sum()), "max_abs_dR": float((both.R_r13 - both.R_me).abs().max()),
                    "n_dR_gt_1e-9": int(((both.R_r13 - both.R_me).abs() > 1e-9).sum()),
                    "mean_R_r13": float(a.R.mean()), "mean_R_me": float(b.R.mean())}
print(json.dumps(out))
json.dump(out, open(core.HERE / "reconcile.json", "w"), indent=1)
