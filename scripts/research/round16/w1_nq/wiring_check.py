"""Wiring check: im_rule.run (standalone) must give the research trades of I1g3 (design + validation, NQ and ES)
exactly; writes the reference trade lists ref_I1g3_<inst>.csv for a paper-module test."""
import json
import sys
import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
sys.path.insert(0, ".")
import common as C  # noqa: E402
import im_rule  # noqa: E402

res = {}
ref = pd.concat([pd.read_parquet("out/r2/I1g3_design.parquet"), pd.read_parquet("out/valid/I1g3_valid.parquet")])
for inst, cs in (("NQ", 0.25 + 2.25 / 20), ("ES", 0.25 + 2.25 / 50)):
    got = im_rule.run(dict(cost_side=cs, skip_dates=im_rule.cme_expiry_weeks()), C.bars(inst), "2017-01-01", "2027-01-01")
    want = ref[ref.inst == inst].sort_values("entry_t").reset_index(drop=True)
    same_n = len(got) == len(want)
    m = min(len(got), len(want))
    eq = lambda a, b: bool(np.allclose(got[a].to_numpy(float)[:m], want[b].to_numpy(float)[:m]))  # noqa: E731
    res[inst] = dict(n_rule=len(got), n_research=len(want), same_n=same_n,
                     same_entry_t=bool((pd.DatetimeIndex(got.entry_t[:m]) == pd.DatetimeIndex(want.entry_t[:m])).all()),
                     same_entry=eq("entry", "entry"), same_exit=eq("exit", "exit"), same_r=eq("r", "r"),
                     same_side=eq("side", "side"))
    cols = ["entry_t", "side", "entry", "stop", "target", "exit_t", "exit", "r", "why", "ub", "lb", "vwap", "risk"]
    got[cols].to_csv(f"ref_I1g3_{inst}.csv", index=False)
print(json.dumps(res))
