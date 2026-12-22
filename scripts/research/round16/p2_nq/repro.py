"""Proof: this folder reproduces W1's I1g3 trades exactly (design 2,472 trades, mean +0.107R) and the ref CSVs."""

from __future__ import annotations

import json
import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
import base as B  # noqa: E402
import im2  # noqa: E402
import im_rule  # noqa: E402  (W1's own function)


def main():
    out = {}
    allv = []
    for inst in B.INSTS:
        p = dict(cost_side=B.COST[inst], skip_dates=im_rule.cme_expiry_weeks())
        mine = im2.run(p, B.bars(inst), None, None)
        theirs = im_rule.run(p, B.bars(inst), None, None)
        ref = pd.read_csv(B.W1 / f"ref_I1g3_{inst}.csv")
        same_fn = len(mine) == len(theirs) and np.array_equal(mine.r.to_numpy(), theirs.r.to_numpy())
        same_ref = (len(mine) == len(ref)
                    and (pd.to_datetime(mine.entry_t, utc=True).astype(str).to_numpy()
                         == pd.to_datetime(ref.entry_t, utc=True).astype(str).to_numpy()).all()
                    and np.allclose(mine.r.to_numpy(float), ref.r.to_numpy(float), rtol=0, atol=1e-9))
        mine["inst"] = inst
        allv.append(mine)
        out[inst] = dict(n=len(mine), same_as_im_rule=bool(same_fn), same_as_ref_csv=bool(same_ref))
    t = B.label(pd.concat(allv, ignore_index=True))
    d = B.pick(t, "design")
    out["design"] = dict(n=len(d), mean_r=round(float(d.r.mean()), 4))
    out["choose"] = B.score(t, "choose")
    out["check"] = B.score(t, "check")
    t.to_parquet(B.OUT / "v0_I1g3_all.parquet")  # validation rows stay unread until FREEZE.md
    print(json.dumps(out, default=str))


if __name__ == "__main__":
    np.seterr(all="ignore")
    main()
