"""Round 1 / round 2 design screen: every version on DESIGN signals only (no validation number is computed), 1x and
2x costs, cells, both controls and the design pass check. Usage: python round1.py [round1|round2]
Writes out/design_<round>.json and out/trades/<id>_design_k{1,2}.parquet."""
from __future__ import annotations

import json
import sys

import numpy as np

import evalx
import fam
import lib
import versions

TR = lib.OUT / "trades"
TR.mkdir(exist_ok=True)


def design(v: dict, force_ctrl: bool = False) -> dict:
    t1 = fam.run(v, 1.0, split="design")
    t2 = fam.run(v, 2.0, split="design")
    if t1.empty:
        return {"v": v, "s1": {"n": 0}, "s2": {"n": 0}, "check": {"PASS": False}}
    t1.to_parquet(TR / f"{v['id']}_design_k1.parquet")
    t2.to_parquet(TR / f"{v['id']}_design_k2.parquet")
    s1, s2 = lib.stats(t1), lib.stats(t2)
    pre = evalx.check_design(s1, s2, np.array([]), np.array([]), s1["meanR"])
    others = all(x for k_, x in pre.items() if k_ not in ("PASS", "beats_ctrl_a", "beats_ctrl_b"))
    if others or force_ctrl:          # DEVIATIONS.md 1: controls only where they can change the verdict
        ca = fam.control_means(v, t1, "design", "a")
        cb = fam.control_means(v, t1, "design", "b")
    else:
        ca = cb = np.array([])
    chk = evalx.check_design(s1, s2, ca, cb, s1["meanR"])
    q = lambda c: [float(np.mean(c)), float(np.percentile(c, 95))] if len(c) else None
    return {"v": v, "s1": s1, "s2": s2, "cells": evalx.by_cells(t1), "ctrl_a_mean_p95": q(ca),
            "ctrl_b_mean_p95": q(cb), "check": chk}


if __name__ == "__main__":
    rnd = sys.argv[1] if len(sys.argv) > 1 else "round1"
    vs = versions.ROUND1 if rnd == "round1" else json.loads((lib.OUT / f"versions_{rnd}.json").read_text())
    res = []
    for v in vs:
        r = design(v)
        res.append(r)
        s1, s2 = r["s1"], r["s2"]
        print(v["id"], v["fam"], v["side"], v["entry"], "n", s1.get("n"), "fill", round(s1.get("fill", 0), 2),
              "mR", round(s1.get("meanR", np.nan), 3), "2x", round(s2.get("meanR", np.nan), 3),
              "pf", round(s1.get("pf", np.nan), 2), "b5", round(s1.get("boot5", np.nan), 3),
              "win", round(s1.get("win", np.nan), 2), "ca95", r.get("ctrl_a_mean_p95"),
              "pass", r["check"]["PASS"], flush=True)
        (lib.OUT / f"design_{rnd}.json").write_text(json.dumps(res, indent=1, default=str))
