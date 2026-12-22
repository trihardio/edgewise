"""Runs a list of versions on one split at 1x and 2x costs; writes trades and a summary table.

  .venv/bin/python run_round.py <tag> <split> V1 V2 ...     (tag: r1 | r2 | valid)
Design rounds print only design numbers. At most 4 worker processes.
"""

from __future__ import annotations

import json
import sys
import warnings
from multiprocessing import Pool

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
import common as C  # noqa: E402
import versions as V  # noqa: E402
from common import stats  # noqa: E402

OUT = C.HERE / "out"


def one(args):
    name, split, tag = args
    import r2  # noqa: F401  (registers R2 versions in V.VERSIONS)
    res = {"version": name, "family": V.VERSIONS[name][0], "split": split}
    for mult in (1.0, 2.0):
        tr = V.ensure_cols(V.run_version(name, split, cost_mult=mult))
        sfx = "" if mult == 1 else "_2x"
        (OUT / tag).mkdir(parents=True, exist_ok=True)
        tr.to_parquet(OUT / tag / f"{name}_{split}{sfx}.parquet")
        s = stats.summary(tr)
        if mult == 1:
            res.update({k: s.get(k) for k in ("n", "orders", "fill", "win", "be_win", "mean_r", "pf", "total_r",
                                              "per_year", "max_dd_pct", "avg_win_r", "t")})
            res["days"] = V.days_count(tr)
            f = tr[tr.filled]
            res["cost_r_med"] = round(float(f.cost_r.median()), 3) if len(f) else None
            res["gross_mean"] = round(float(f.r_gross.mean()), 4) if len(f) else None
            res["regime"] = V.regime_table(tr) if len(f) else {}
            res["years"] = V.year_table(tr) if len(f) else {}
            res["by_inst"] = {k: (int(len(x)), round(float(x.r.mean()), 4)) for k, x in f.groupby("inst")} if len(f) else {}
            res["why"] = f.why.value_counts().to_dict() if len(f) else {}
            if "pct" in f:
                res["mean_pct"] = round(float(f.pct.mean() * 100), 4)
            mc = stats.monte_carlo(tr) if len(f) >= 10 else {}
            res["boot5"] = mc.get("mean_r", [None])[0]
            res["mc"] = mc
        else:
            res["mean_r_2x"], res["pf_2x"] = s.get("mean_r"), s.get("pf")
    return res


def main():
    tag, split, names = sys.argv[1], sys.argv[2], sys.argv[3:]
    with Pool(min(4, len(names))) as p:
        rows = p.map(one, [(n, split, tag) for n in names], chunksize=1)
    OUT.mkdir(exist_ok=True)
    path = OUT / f"{tag}_{split}.json"
    old = json.loads(path.read_text()) if path.exists() else {}
    for r in rows:
        old[r["version"]] = r
    path.write_text(json.dumps(old, indent=1, default=str))
    cols = ["version", "n", "days", "win", "be_win", "mean_r", "gross_mean", "pf", "mean_r_2x", "boot5", "per_year",
            "cost_r_med"]
    df = pd.DataFrame(rows)[cols]
    print(df.to_string(index=False))


if __name__ == "__main__":
    np.seterr(all="ignore")
    main()
