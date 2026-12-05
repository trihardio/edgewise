"""Basis search, stage 3: the protocol's validation checks on versions that passed the fast bar (fast simulator,
engine-equivalent; finalists are re-run on the real engine by engine_run.py):
  random   200 draws each, same exits, one trade per draw (seed 7):
           any day  = the same coin, a random signal-able validation day inside the rule's BTC filter
           same day = a random other coin signal-able on the same signal day
  t        mean R by entry day
  years    mean R per validation year (2022 Aug-Dec, 2023, 2024 H1)
  steps    every condition threshold one step either way (x0.8 / x1.25 of its distance from the bound; booleans to
           their sibling) and every exit parameter one step (stop ATR +-0.5, time stop, target +-0.5R, trail +-0.5 ATR)
  w/o best 3 coins, w/o best 3 months (by total R), 2x costs
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402
import search as S  # noqa: E402
import sim  # noqa: E402
import versions as V  # noqa: E402

BOUNDED = {"rb180": 100.0, "rb90": 100.0, "rb3_180": 100.0, "rf180": 100.0, "rf1_180": 100.0, "b_rb180": 100.0,
           "rsi14": 100.0, "rsi3": 100.0, "cl": 1.0}
ZERO_STEP = {"zb90": 0.25, "zb30": 0.25, "zb3_90": 0.25, "z20": 0.25, "z50": 0.25, "b_zb90": 0.25, "zf90": 0.25,
             "sma50r": 0.02, "sma200r": 0.02, "bas1": 0.01, "bas3": 0.01, "f3": 0.005, "f1": 0.005, "db7": 0.01}
SIBLING = {"hi20": "hi55", "hi55": "hi20", "lo20": "lo55", "lo55": "lo20", "b_up200": "b_up50", "b_up50": "b_up200"}
VAL_YEARS = (lib.CUT - lib.VAL_START).days / 365.25


def cond_steps(c) -> list:
    f, op, t = c
    if f in SIBLING:
        return [[SIBLING[f], op, t]]
    if t == 0:
        s = ZERO_STEP[f]
        return [[f, op, -s], [f, op, s]]
    if f in BOUNDED:
        tail = t if op == "<" else BOUNDED[f] - t
        return [[f, op, tail * k if op == "<" else BOUNDED[f] - tail * k] for k in (0.8, 1.25)]
    return [[f, op, t * k] for k in (0.8, 1.25)]


def exit_steps(x: dict) -> list[dict]:
    out = [{**x, "m": x["m"] - 0.5}, {**x, "m": x["m"] + 0.5}]
    out += [{**x, "ts": t} for t in {7: (5, 10), 14: (10, 20), 30: (20, 40)}[x["ts"]]]
    if x["tg"].startswith("rr"):
        k = float(x["tg"][2:])
        out += [{**x, "tg": f"rr{k - 0.5:g}"}, {**x, "tg": f"rr{k + 0.5:g}"}]
    if x["tg"] == "trail":
        tm = float(x.get("tm", 3.0))
        out += [{**x, "tm": tm - 0.5}, {**x, "tm": tm + 0.5}]
    return out


def neighbours(v: dict) -> list[dict]:
    out = []
    for i, c in enumerate(v["conds"]):
        for c2 in cond_steps(c):
            out.append({**v, "conds": [*v["conds"][:i], c2, *v["conds"][i + 1:]], "step": f"cond{i}:{c2}"})
    for x in exit_steps(v["x"]):
        out.append({**v, "x": x, "step": f"exit:{sim.xid(x)}"})
    return out


def taken(P: sim.Panel, v: dict, cost_mult: float = 1.0) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(taken signal rows over the whole panel, R, exit rows); exit maps when the exit is in the grid at 1x costs,
    else the simulator on this version's own signal rows."""
    d = 1 if v["side"] == "L" else -1
    sig = np.flatnonzero(V.entry_mask(P, v))
    if cost_mult == 1.0 and sim.map_path(v["x"], d).exists():
        R, XK = sim.load_map(v["x"], d)
    else:
        R, XK = sim.build_map(P, v["x"], d, rows=sig, cost_mult=cost_mult)
    return sim.sequence(sig, R, XK), R, XK


def in_set(P: sim.Panel, tk: np.ndarray, uni: str, which: str) -> np.ndarray:
    win = np.r_[P.window(which)[1:], False]
    return tk[(np.r_[P.X[uni][1:], False] & win)[tk]]


def basic(P: sim.Panel, tk: np.ndarray, R: np.ndarray, years=(2022, 2023, 2024), span: float = VAL_YEARS) -> dict:
    r = R[tk]
    out = {"n": len(tk)}
    if not len(tk):
        return out
    wins, losses = r[r > 0], -r[r <= 0]
    aw, al = (wins.mean() if len(wins) else 0.0), (losses.mean() if len(losses) else 0.0)
    out |= {"r": float(r.mean()), "win": float((r > 0).mean()), "be_win": float(al / (aw + al)) if aw + al > 0 else None,
            "per_year": round(len(tk) / span, 1), "t": S.t_by_day(r, P.day[tk]), "days": int(len(np.unique(P.day[tk]))),
            "pf": float(wins.sum() / losses.sum()) if losses.sum() > 0 else None}
    yr = P.year[tk + 1]
    out["years"] = {int(y): [int((yr == y).sum()), float(r[yr == y].mean()) if (yr == y).any() else None] for y in years}
    by_c = pd.Series(r).groupby(P.sym[tk]).sum().sort_values(ascending=False)
    keep = ~np.isin(P.sym[tk], by_c.index[:3])
    out["r_wo3coins"] = float(r[keep].mean()) if keep.any() else None
    by_m = pd.Series(r).groupby(P.month[tk + 1]).sum().sort_values(ascending=False)
    keep = ~np.isin(P.month[tk + 1], by_m.index[:3])
    out["r_wo3months"] = float(r[keep].mean()) if keep.any() else None
    return out


def random_checks(P: sim.Panel, v: dict, n_draws: int = 200, seed: int = 7) -> dict:
    d = 1 if v["side"] == "L" else -1
    tk, R, _ = taken(P, v)
    tv = in_set(P, tk, v["uni"], "val")
    if len(tv) < 5:
        return {}
    rng = np.random.default_rng(seed)
    actual = float(R[tv].mean())
    win = np.r_[P.window("val")[1:], False]
    elig = P.can & np.r_[P.X[v["uni"]][1:], False] & win & np.isfinite(R)
    mk = V.market_mask(P, v)
    pool_any = np.flatnonzero(elig & mk)
    by_sym = {s: pool_any[P.symcode[pool_any] == s] for s in np.unique(P.symcode[tv])}
    pool_day = np.flatnonzero(elig)
    by_day = {dd: pool_day[P.day[pool_day] == dd] for dd in np.unique(P.day[tv])}
    any_m, same_m = [], []
    for _ in range(n_draws):
        ra = [R[rng.choice(by_sym[s])] for s in P.symcode[tv] if len(by_sym[s])]
        any_m.append(np.mean(ra))
        rs = []
        for j in tv:
            pl = by_day[P.day[j]]
            pl = pl[P.symcode[pl] != P.symcode[j]]
            if len(pl):
                rs.append(R[rng.choice(pl)])
        same_m.append(np.mean(rs) if rs else np.nan)
    any_m, same_m = np.asarray(any_m), np.asarray(same_m)
    return {"actual": actual, "any_day": float(np.mean(any_m < actual)), "same_day": float(np.nanmean(same_m < actual)),
            "any_mean": float(any_m.mean()), "same_mean": float(np.nanmean(same_m))}


def full(P: sim.Panel, v: dict, draws: int = 200) -> dict:
    tk, R, _ = taken(P, v)
    tv = in_set(P, tk, v["uni"], "val")
    out = {"val": basic(P, tv, R)}
    tt = in_set(P, tk, v["uni"], "train")
    out["train"] = basic(P, tt, R, (2020, 2021, 2022), (lib.TRAIN_END - lib.TRAIN_START).days / 365.25)
    t2, R2, _ = taken(P, v, 2.0)
    out["val"]["r_x2"] = float(R2[in_set(P, t2, v["uni"], "val")].mean())
    out["random"] = random_checks(P, v, draws)
    nb = []
    for w in neighbours(v):
        tk_w, R_w, _ = taken(P, w)
        tw = in_set(P, tk_w, v["uni"], "val")
        nb.append({"step": w["step"], "n": len(tw), "r": float(R_w[tw].mean()) if len(tw) else None})
    out["steps"] = nb
    return out


def verdict(c: dict) -> dict:
    val, rnd = c["val"], c.get("random", {})
    rs = [s["r"] for s in c["steps"]]
    checks = {
        "any_day>=95": rnd.get("any_day", 0) >= 0.95, "same_day>=95": rnd.get("same_day", 0) >= 0.95,
        "t>=2.5": (val.get("t") or 0) >= 2.5,
        "each_year>0": all(n > 0 and r is not None and r > 0 for n, r in val.get("years", {}).values()),
        "steps>0": all(r is not None and r > 0 for r in rs),
        "wo3coins>0": (val.get("r_wo3coins") or -1) > 0, "wo3months>0": (val.get("r_wo3months") or -1) > 0,
        "x2>0": (val.get("r_x2") or -1) > 0,
    }
    return {"checks": checks, "pass": all(checks.values()), "failed": [k for k, ok in checks.items() if not ok]}
