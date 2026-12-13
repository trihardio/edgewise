"""Round 3: ONE validation read per finalist (out/finalists.json), then control (a) on validation, Monte Carlo
(design and validation), and the demo account at 0.25% and 1%, 1x and 2x costs. A regime-gated finalist is also read
without its gate (reported both ways). Writes out/validation.json and out/trades/<id>_validation_k{1,2}.parquet."""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
import yaml

import evalx
import fam
import lib

LIM = yaml.safe_load((lib.ROOT / "config" / "risk.yaml").read_text())["account"]
TR = lib.OUT / "trades"


def read(v: dict, tag: str) -> dict:
    t1 = fam.run(v, 1.0, split="validation")
    t2 = fam.run(v, 2.0, split="validation")
    t1.to_parquet(TR / f"{tag}_validation_k1.parquet")
    t2.to_parquet(TR / f"{tag}_validation_k2.parquet")
    s1, s2 = lib.stats(t1), lib.stats(t2)
    ca = fam.control_means(v, t1, "validation", "a")
    cb = fam.control_means(v, t1, "validation", "b")
    if not (TR / f"{v['id']}_design_k1.parquet").exists():      # a no-gate twin: its design trades
        fam.run(v, 1.0, split="design").to_parquet(TR / f"{v['id']}_design_k1.parquet")
        fam.run(v, 2.0, split="design").to_parquet(TR / f"{v['id']}_design_k2.parquet")
    d1 = pd.read_parquet(TR / f"{v['id']}_design_k1.parquet")
    d2 = pd.read_parquet(TR / f"{v['id']}_design_k2.parquet")
    out = {"v": v, "s1": s1, "s2": s2, "cells": evalx.by_cells(t1),
           "ctrl_a_mean_p95": [float(np.mean(ca)), float(np.percentile(ca, 95))],
           "ctrl_b_mean_p95": [float(np.mean(cb)), float(np.percentile(cb, 95))],
           "check": evalx.check_validation(t1, s1, s2, ca),
           "mc_design": evalx.monte_carlo(d1), "mc_validation": evalx.monte_carlo(t1)}
    demo = {}
    for name, tt in (("design", {1: d1, 2: d2}), ("validation", {1: t1, 2: t2})):
        for k, t in tt.items():
            for rp in (0.25, 1.0):
                demo[f"{name}_k{k}_risk{rp}"] = evalx.demo(t, rp, LIM, shuffle=500 if (k == 1) else 0)
    out["demo"] = demo
    return out


if __name__ == "__main__":
    fin = json.loads((lib.OUT / "finalists.json").read_text())
    res = []
    for v in fin:
        r = read(v, v["id"])
        res.append(r)
        print(v["id"], "val n", r["s1"].get("n"), "mR", round(r["s1"].get("meanR", np.nan), 3), "2x",
              round(r["s2"].get("meanR", np.nan), 3), "pass", r["check"]["PASS"], flush=True)
        if v.get("regimes"):
            v0 = {**v, "regimes": None, "id": v["id"] + "_nogate"}
            r0 = read(v0, v0["id"])
            res.append(r0)
            print(v0["id"], "val n", r0["s1"].get("n"), "mR", round(r0["s1"].get("meanR", np.nan), 3), flush=True)
        (lib.OUT / "validation.json").write_text(json.dumps(res, indent=1, default=str))
