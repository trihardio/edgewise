"""Round 3 of PREREG: controls on design (to admit finalists), then ONE validation read per finalist.

  .venv/bin/python val.py design <version>    controls on design only (no validation bar is read)
  .venv/bin/python val.py valid <version>     the validation read: summary 1x/2x, controls, without-best, years,
                                              regimes, Monte Carlo, demo 0.25% / 1% at 1x and 2x, gates, verdict
Writes out/val_<mode>_<version>.json.
"""

from __future__ import annotations

import json
import sys
import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
import common as C  # noqa: E402
import controls as K  # noqa: E402
import r2  # noqa: E402,F401
import versions as V  # noqa: E402
from common import stats  # noqa: E402

sys.path.insert(0, str(C.LIT))
import round3  # noqa: E402

OUT = C.HERE / "out"


def load(tag, name, split, sfx=""):
    p = OUT / tag / f"{name}_{split}{sfx}.parquet"
    if p.exists():
        return V.ensure_cols(pd.read_parquet(p))
    return None


def get(name, split, mult):
    for tag in ("r1", "r2", "valid"):
        x = load(tag, name, split, "" if mult == 1 else "_2x")
        if x is not None:
            return x
    tr = V.ensure_cols(V.run_version(name, split, cost_mult=mult))
    (OUT / "valid").mkdir(parents=True, exist_ok=True)
    tr.to_parquet(OUT / "valid" / f"{name}_{split}{'' if mult == 1 else '_2x'}.parquet")
    return tr


def without_best(tr):
    f = tr[tr.filled]
    out = {}
    by = f.groupby("inst").r.sum().sort_values(ascending=False)
    if len(by) >= 2:
        out["wo_best_inst"] = round(float(f[f.inst != by.index[0]].r.mean()), 4)
    day = pd.DatetimeIndex(f.entry_t).tz_convert(C.NY).normalize()
    best = f.groupby(day).r.sum().sort_values(ascending=False).index[:10]
    out["wo_best10_days"] = round(float(f[~day.isin(best)].r.mean()), 4)
    return out


def main(mode, name):
    res = {"version": name}
    d1, d2 = get(name, "design", 1), get(name, "design", 2)
    ds, ds2 = stats.summary(d1), stats.summary(d2)
    dmc = stats.monte_carlo(d1)
    dctl = K.controls(name, "design", d1)
    res["design"] = dict(s=ds, s2x=ds2, mc=dmc, controls=dctl, regime=V.regime_table(d1), years=V.year_table(d1))
    res["design_items"] = {
        "trades>=30": ds.get("n", 0) >= 30, "mean>0_boot5>0": ds.get("mean_r", -1) > 0 and dmc["mean_r"][0] > 0,
        "pf>=1.2": ds.get("pf", 0) >= 1.2, "2x>0": ds2.get("mean_r", -1) > 0,
        "beats_random": dctl["random"] is not None and ds["mean_r"] > dctl["random"],
        "beats_shift": dctl["shift"] is not None and ds["mean_r"] > dctl["shift"]}
    if mode == "valid":
        v1, v2 = get(name, "valid", 1), get(name, "valid", 2)
        vs, vs2 = stats.summary(v1), stats.summary(v2)
        vmc = stats.monte_carlo(v1)
        vctl = K.controls(name, "valid", v1)
        wo = without_best(v1)
        yrs = stats.by_year(v1)
        res["valid"] = dict(s=vs, s2x=vs2, mc=vmc, controls=vctl, wo=wo, regime=V.regime_table(v1),
                            years=yrs.reset_index().to_dict("records"), by_inst=V.ensure_cols(v1).groupby("inst").r
                            .agg(["size", "mean"]).round(4).reset_index().to_dict("records"))
        res["verdict"] = round3.verdict(ds, ds2, dmc, dctl, vs, vs2, vctl, wo, yrs)
        g = stats.gate(ds, vs)
        g["2x>0"] = vs2.get("mean_r", -1) > 0
        g["mc_dd95<=35"] = bool(vmc) and vmc["dd_1"][2] <= 35
        g["all"] = all(v for k, v in g.items() if k not in ("pass", "all"))
        res["grade_b_gates"] = g
        res["demo"] = {f"{rp}%_{m}x": round3.demo(x, rp) for rp in (0.25, 1.0) for m, x in ((1, v1), (2, v2))}
    (OUT / f"val_{mode}_{name}.json").write_text(json.dumps(res, indent=1, default=str))
    print(json.dumps({k: res[k] for k in ("design_items",) if k in res}, default=str))
    if mode == "valid":
        print(json.dumps({"valid": {k: res["valid"]["s"].get(k) for k in ("n", "mean_r", "pf", "win", "be_win")},
                          "2x": res["valid"]["s2x"].get("mean_r"), "verdict": res["verdict"],
                          "gates": res["grade_b_gates"]}, default=str))


if __name__ == "__main__":
    np.seterr(all="ignore")
    main(sys.argv[1], sys.argv[2])
