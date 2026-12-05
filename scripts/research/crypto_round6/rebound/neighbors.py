"""One-step neighbours of a version (each parameter moved to the adjacent grid value) and random mutations."""
from __future__ import annotations

import copy
import numpy as np

# absolute threshold grids per feature (the sign is kept from the version)
GRID = {"roc1": [6, 8, 10, 12, 15, 20], "roc3": [6, 8, 10, 12, 15, 20, 25], "roc7": [8, 10, 12, 15, 18, 20, 25, 30, 35],
        "roc10": [10, 12, 15, 20, 25, 30, 35], "roc14": [12, 15, 20, 25, 30, 40, 50],
        "z20": [0.5, 1.0, 1.5, 2.0, 2.5, 3.0], "z10": [1.0, 1.5, 2.0, 2.5, 3.0], "z30": [1.0, 1.5, 2.0, 2.5, 3.0], "z50": [1.0, 1.5, 2.0, 2.5, 3.0],
        "dd30": [.1, .15, .2, .25, .3, .4, .5, .6], "dd60": [.2, .25, .3, .35, .4, .45, .5, .55, .6, .7], "dd10": [.1, .15, .2, .3],
        "rsi14": [15, 20, 25, 30, 35, 40, 45], "rsi7": [15, 20, 25, 30, 35], "rsi3": [5, 10, 15, 20],
        "cl": [.1, .2, .3, .4, .5, .6, .7], "rvol20": [1.0, 1.2, 1.5, 2.0, 3.0, 4.0], "rvol10": [1.2, 1.5, 2.0, 3.0],
        "b_roc7": [3, 5, 8, 12, 16], "b_roc3": [2, 4, 6, 8, 10], "b_roc1": [2, 4, 6], "b_roc14": [5, 8, 12, 16],
        "wick": [.2, .3, .4, .5, .6], "br_crash15": [.05, .1, .2, .3, .45, .6], "br_crash25": [.02, .05, .1, .2],
        "br_below20": [.5, .6, .75, .9], "br_med_roc7": [3, 4, 6, 8, 12],
        "b_dd30": [.05, .1, .15, .25, .35], "b_dd60": [.1, .15, .25, .35], "b_z20": [.5, 1.0, 1.5, 2.0],
        "vz20": [1.0, 1.5, 2.0, 3.0], "rng_atr": [1.0, 1.5, 2.0, 3.0],
        "dvol30": [1e6, 3e6, 1e7, 3e7, 1e8], "b_rsi14": [20, 30, 40], "green": [0.5], "b_up200": [0.5], "b_up50": [0.5]}
STOP_LOW = [0, .25, .5, .75, 1.0, 1.5, 2.0]; STOP_ATR = [1.0, 1.5, 2.0, 2.5, 3.0, 4.0]; STOP_PCT = [5, 8, 10, 15, 20]
TS = [3, 5, 7, 10, 15, 20, 30, 45]; XR_SMA = [5, 10, 20, 30, 50]; XR_RSI = [45, 50, 55, 60, 70]
TG_ATR = [0.5, 1, 1.5, 2, 3, 4]; TG_RR = [1, 1.5, 2, 3]
AT_R = [0.5, 1.0, 1.5, 2.0, 3.0, 4.0]; PCT = [20, 25, 30, 40, 50]; BE = [0.5, 1.0, 1.5]; TO_R = [0.0, 0.25, 0.5, 1.0, 1.5, 2.0]
TR_MULT = [2.0, 3.0, 4.0]; TR_AFTER = [1.0, 1.5, 2.0, 3.0]; EARLY_RSI = [55, 60, 65, 70]; MIN_R = [0.5, 1.0, 1.5]


def _step(grid: list[float], x: float, d: int) -> float | None:
    k = int(np.argmin([abs(g - x) for g in grid])) + d
    return grid[k] if 0 <= k < len(grid) else None


def _cond_step(c: tuple, d: int):
    f, op, thr = c
    if f not in GRID or f in ("green", "b_up200", "b_up50"):
        return None
    sign = -1 if thr < 0 else 1
    nv = _step(GRID[f], abs(thr), d)
    return None if nv is None else (f, op, sign * nv)


def neighbors(v: dict) -> list[dict]:
    """Every version that differs from `v` by one parameter moved one grid step (both directions)."""
    out = []
    def put(w):
        out.append(w)
    for d in (-1, 1):
        for key in ("trig", "conf"):
            for k, c in enumerate(v[key]):
                nc = _cond_step(tuple(c), d)
                if nc is not None:
                    w = copy.deepcopy(v); w[key][k] = list(nc); put(w)
        if v["conf"]:
            m = v["min"] + d
            if 1 <= m <= len(v["conf"]):
                w = copy.deepcopy(v); w["min"] = m; put(w)
        kind, val = v["stop"]
        nv = _step({"low": STOP_LOW, "atr": STOP_ATR, "pct": STOP_PCT}[kind], val, d)
        if nv is not None:
            w = copy.deepcopy(v); w["stop"] = [kind, nv]; put(w)
        nt = _step(TS, v["ts"], d)
        if nt is not None:
            w = copy.deepcopy(v); w["ts"] = nt; put(w)
        if v["xr"]:
            nv = _step(XR_SMA if v["xr"][0] == "sma" else XR_RSI, v["xr"][1], d)
            if nv is not None:
                w = copy.deepcopy(v); w["xr"] = [v["xr"][0], nv]; put(w)
        if v["tgt"]:
            nv = _step(TG_ATR if v["tgt"][0] == "atr" else TG_RR, v["tgt"][1], d)
            if nv is not None:
                w = copy.deepcopy(v); w["tgt"] = [v["tgt"][0], nv]; put(w)
        man = v.get("man")
        if man:
            for k, p in enumerate(man.get("partials") or []):
                for fld, grid in (("at_r", AT_R), ("pct", PCT)):
                    nv = _step(grid, p[fld], d)
                    if nv is not None:
                        w = copy.deepcopy(v); w["man"]["partials"][k][fld] = nv
                        if sum(q["pct"] for q in w["man"]["partials"]) <= 100 and sorted(q["at_r"] for q in w["man"]["partials"]) == [q["at_r"] for q in w["man"]["partials"]]:
                            put(w)
            if man.get("breakeven_at_r") is not None:
                nv = _step(BE, man["breakeven_at_r"], d)
                if nv is not None:
                    w = copy.deepcopy(v); w["man"]["breakeven_at_r"] = nv; put(w)
            for k, p in enumerate(man.get("lock") or []):
                for fld, grid in (("at_r", AT_R), ("to_r", TO_R)):
                    nv = _step(grid, p[fld], d)
                    if nv is not None:
                        w = copy.deepcopy(v); w["man"]["lock"][k][fld] = nv
                        if all(q["to_r"] < q["at_r"] for q in w["man"]["lock"]):
                            put(w)
            te = man.get("take_early")
            if te:
                for fld, grid in (("min_r", MIN_R),):
                    nv = _step(grid, te[fld], d)
                    if nv is not None:
                        w = copy.deepcopy(v); w["man"]["take_early"][fld] = nv; put(w)
                nc = _cond_step(tuple(te["rule"]), d)
                if nc is not None:
                    w = copy.deepcopy(v); w["man"]["take_early"]["rule"] = list(nc); put(w)
            tr = man.get("trail")
            if tr:
                for fld, grid in (("mult", TR_MULT), ("after_r", TR_AFTER)):
                    nv = _step(grid, tr[fld], d)
                    if nv is not None:
                        w = copy.deepcopy(v); w["man"]["trail"][fld] = nv; put(w)
    return out
