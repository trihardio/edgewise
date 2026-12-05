"""Best versions by training t-stat (I1: n>=100, I2: n>=30 because no I2 version reaches 100): full training evaluation of
the top 5 per idea, and ONE diagnostic validation look at the single best per idea (none qualified for validation under
the pre-registered rule, so these cannot become finalists). Also the managed-vs-plain table for the best signal set."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
import pandas as pd
import core
import evaluate as ev
import prereg as PR

d = pd.read_csv(core.OUT / "versions_train.csv")
res = {}
for idea, nmin in (("I1", 100), ("I2", 30)):
    x = d[(d.idea == idea) & (d.n >= nmin)].sort_values("t_day", ascending=False)
    seen, top = set(), []
    for _, r in x.iterrows():
        key = (r.sig_id, r.exit)  # identical trades under 'gate none' vs 'first' are different sig_ids: keep first, skip exact duplicates by trade stats
        sig = (round(r.mean_r, 6), int(r.n), r.exit)
        if sig in seen:
            continue
        seen.add(sig)
        top.append(r)
        if len(top) == 5:
            break
    res[idea] = {"train_top5": [], "managed_table": []}
    for r in top:
        sigp, exp = json.loads(r.sig), json.loads(r.exit)
        M = ev.full_eval(idea, sigp, exp, PR.TRAIN)
        res[idea]["train_top5"].append({"sig": sigp, "exit": exp, "M": M})
        print(idea, "TRAIN", json.dumps(sigp), json.dumps(exp), "n", M["n"], "R", round(M["mean_r"], 3), "t", round(M["t_day"], 2),
              "pAny", M.get("pct_any"), "pSame", M.get("pct_same"), flush=True)
    best = res[idea]["train_top5"][0]
    # managed exits beside plain (same signal set, same stop / rule / hold)
    for mg in ("plain", "be", "part_be", "lock"):
        e2 = {**best["exit"], "manage": mg}
        T = ev.run_version(idea, best["sig"], e2, ev.Cost(), PR.TRAIN)
        Mm = core.metrics(T, core.years_of(PR.TRAIN), by_year=False)
        res[idea]["managed_table"].append({"manage": mg, "n": Mm["n"], "mean_r": Mm["mean_r"], "win": Mm["win"], "avg_pct": Mm["avg_pct"], "t_day": Mm["t_day"]})
    # the single diagnostic validation look
    V = ev.full_eval(idea, best["sig"], best["exit"], PR.VAL)
    res[idea]["val_diag"] = V
    mv = {k: (round(v, 3) if isinstance(v, float) else v) for k, v in V.items() if k not in ("robust", "yr")}
    print(idea, "VAL (diagnostic)", mv, flush=True)
    print("   per-year", V.get("yr"), "robust", {a: b for a, b in V.get("robust", {}).items() if a != "neighbours"})
(core.OUT / "final_eval.json").write_text(json.dumps(res, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)))
