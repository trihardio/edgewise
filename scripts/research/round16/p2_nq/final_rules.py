"""Final rules of phase 2 (after the validation read): parameter JSONs, wiring proof, reference trade lists.

- S1 v5 = v0 = W1 I1g3: im2.run with the defaults (== W1 im_rule.run, proven by repro.py) per instrument.
- S2 v5 = v1: s2_rule.run (standalone), proven here identical to the research path orb2.run (lit_amd sim.py).
Writes final_S1_params.json, final_S2_params.json, ref_S1_v5_{NQ,ES}.csv, ref_S2_v5_{NQ,ES}.csv; prints the check.
"""

import json
import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
import base as B  # noqa: E402
import im2  # noqa: E402
import orb2  # noqa: E402
import s2_rule  # noqa: E402

COLS = ["entry_t", "side", "entry", "stop", "target", "exit_t", "exit", "r", "why"]
out = {}
p1 = {inst: dict(session_open="09:30", cost_side=B.COST[inst], roll_weeks=True) for inst in B.INSTS}
p2 = {inst: dict(s2_rule.DEFAULT, cost_side=B.COST[inst]) for inst in B.INSTS}
(B.HERE / "final_S1_params.json").write_text(json.dumps(
    {"function": "im2.run (== w1_nq/im_rule.run)", "skip_dates": "cme_expiry_weeks() when roll_weeks", **p1}, indent=1))
(B.HERE / "final_S2_params.json").write_text(json.dumps({"function": "s2_rule.run", **p2}, indent=1))
res = orb2.run({"body_min": 0.25}, end=None)
for inst in B.INSTS:
    bars = B.bars(inst)
    q = dict(cost_side=B.COST[inst], skip_dates=im2.cme_expiry_weeks())
    t1 = im2.run(q, bars, None, None)
    t1[COLS + ["ub", "lb", "vwap", "risk"]].to_csv(B.HERE / f"ref_S1_v5_{inst}.csv", index=False)
    t2 = s2_rule.run(p2[inst], bars, None, None)
    t2[COLS + ["risk"]].to_csv(B.HERE / f"ref_S2_v5_{inst}.csv", index=False)
    r = res[res.inst == inst].sort_values("entry_t").reset_index(drop=True)
    same = (len(r) == len(t2)
            and (pd.to_datetime(r.entry_t, utc=True).to_numpy() == pd.to_datetime(t2.entry_t, utc=True).to_numpy()).all()
            and (pd.to_datetime(r.exit_t, utc=True).to_numpy() == pd.to_datetime(t2.exit_t, utc=True).to_numpy()).all()
            and np.allclose(r.r.to_numpy(float), t2.r.to_numpy(float), rtol=0, atol=1e-9))
    w1 = pd.read_csv(B.W1 / f"ref_I1g3_{inst}.csv")
    s1_same = len(w1) == len(t1) and np.allclose(w1.r.to_numpy(float), t1.r.to_numpy(float), rtol=0, atol=1e-9)
    out[inst] = dict(S1_trades=len(t1), S1_same_as_W1_ref=bool(s1_same), S2_trades=len(t2), S2_research=len(r),
                     S2_identical=bool(same))
print(json.dumps(out))
