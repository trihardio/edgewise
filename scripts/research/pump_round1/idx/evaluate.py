"""Full evaluation of ONE version on one window: metrics, demo account, 200+200 random draws, robustness."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
import core
import prereg as PR
from sim import Cost, Exit

G = core.get_G()
_super: dict = {}


def run_version(idea: str, sigp: dict, exp: dict, cost: Cost, win: tuple[str, str]):
    if idea not in _super:
        _super[idea] = core.superset(G, idea)
    cand = _super[idea]
    m = core.sig_mask(G, idea, cand, sigp)
    out = core.simulate(G, cand, core.exit_of(exp), cost)
    return core.trades(G, cand, out, m, win, sigp.get("gap", "none"))


def neighbours(idea: str, sigp: dict, exp: dict) -> list[tuple[str, dict, dict]]:
    """Every one-step move on the numeric ladders (signal parameters and exit parameters)."""
    res = []

    def step(lad: list, v):
        if v not in lad:
            return []
        i = lad.index(v)
        return [lad[j] for j in (i - 1, i + 1) if 0 <= j < len(lad)]

    for k in ("ret_min", "vmult_min", "base", "gap", "pkm_min", "dd_max", "heavy_min", "vr_min"):
        if k in sigp and sigp[k] != "none":
            for v in step(PR.LADDER[k], sigp[k]):
                res.append((f"{k}={v}", {**sigp, k: v}, exp))
    kind, val = exp["stop"]
    for v in step(PR.LADDER[kind], val):
        res.append((f"stop {kind}={v}", sigp, {**exp, "stop": [kind, v]}))
    for r in exp["rule"]:
        if r.startswith("trail"):
            for v in step(PR.LADDER["trail"], float(r.split(":")[1])):
                res.append((f"trail={v}", sigp, {**exp, "rule": [f"trail:{v}"]}))
        if r.startswith("sma"):
            for v in step(PR.LADDER["sma"], int(r.split(":")[1])):
                res.append((f"sma={v}", sigp, {**exp, "rule": [f"sma:{v}"]}))
    for v in step(PR.LADDER["tmax"], exp["tmax"]):
        res.append((f"tmax={v}", sigp, {**exp, "tmax": v}))
    return res


def full_eval(idea: str, sigp: dict, exp: dict, win: tuple[str, str], cost: Cost = Cost(), checks: bool = True) -> dict:
    yrs = core.years_of(win)
    T = run_version(idea, sigp, exp, cost, win)
    M = core.metrics(T, yrs)
    if not T.n:
        return M
    M["demo"] = core.demo(G, T)
    M["reasons"] = {r: int((T.reason == i).sum()) for i, r in enumerate(["stop", "stop_gap", "rule", "time", "end_of_data", "target", "stop_blocked", "rule_blocked"]) if (T.reason == i).any()}
    if not checks:
        return M
    ex = core.exit_of(exp)
    pool = core.all_days(G, ex, cost, sigp["floor"], win)
    d = core.draws(G, T, ex, cost, sigp["floor"], win, pool=pool)
    M["pct_any"], M["pct_same"] = core.pctile(M["mean_r"], d["any"]), core.pctile(M["mean_r"], d["same"])
    M["ctrl_any_mean"], M["ctrl_same_mean"] = float(d["any"].mean()), float(d["same"].mean())
    # robustness
    rb = {}
    by = {}
    for s_, r_ in zip(T.sid, T.r):
        by[s_] = by.get(s_, 0.0) + r_
    top = set(sorted(by, key=by.get, reverse=True)[:3])
    k = ~np.isin(T.sid, list(top))
    rb["no_best3_symbols"] = float(T.r[k].mean()) if k.any() else float("nan")
    bm = {}
    for m_, r_ in zip(T.ym, T.r):
        bm[m_] = bm.get(m_, 0.0) + r_
    topm = set(sorted(bm, key=bm.get, reverse=True)[:3])
    k = ~np.isin(T.ym, list(topm))
    rb["no_best3_months"] = float(T.r[k].mean()) if k.any() else float("nan")
    T2 = run_version(idea, sigp, exp, Cost(mult=2.0, tick=cost.tick), win)
    rb["costs_2x_mean_r"] = float(T2.r.mean()) if T2.n else float("nan")
    rb["costs_2x_n"] = T2.n
    nb = []
    for name, sp, ep in neighbours(idea, sigp, exp):
        Tn = run_version(idea, sp, ep, cost, win)
        nb.append((name, Tn.n, float(Tn.r.mean()) if Tn.n else float("nan")))
    rb["neighbours"] = nb
    rb["neighbours_all_positive"] = bool(nb) and all(x[2] > 0 for x in nb)
    rb["neighbours_min"] = min((x[2] for x in nb), default=float("nan"))
    M["robust"] = rb
    return M
