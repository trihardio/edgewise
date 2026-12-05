"""Sensitivity: best-by-t versions of the FLAT-cost sweep (the app engine's 10 bps), training full eval + one diagnostic validation look."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import pandas as pd
import core
import evaluate as ev
import prereg as PR
from sim import Cost

flat = Cost(tick=False)
d = pd.read_csv(core.OUT / "versions_train_flat.csv")
res = {}
for idea, nmin in (("I1", 100), ("I2", 30)):
    r = d[(d.idea == idea) & (d.n >= nmin)].sort_values("t_day", ascending=False).iloc[0]
    sigp, exp = json.loads(r.sig), json.loads(r.exit)
    M = ev.full_eval(idea, sigp, exp, PR.TRAIN, flat)
    V = ev.full_eval(idea, sigp, exp, PR.VAL, flat)
    res[idea] = {"sig": sigp, "exit": exp, "train": M, "val_diag": V}
    for tag, X in (("TRAIN", M), ("VAL(diag)", V)):
        print(idea, "flat", tag, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in X.items() if k not in ("robust", "yr", "reasons")})
        print("    yr", {k: (v[0], round(v[1], 2)) for k, v in X["yr"].items()}, "| robust", {a: (round(b, 3) if isinstance(b, float) else b) for a, b in X["robust"].items() if a != "neighbours"})
(core.OUT / "final_eval_flat.json").write_text(json.dumps(res, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)))
