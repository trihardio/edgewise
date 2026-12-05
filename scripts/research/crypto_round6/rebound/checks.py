"""Rebound search: validation-window checks of a version (finalist rules). Uses the fast simulator (engine-equivalent
mode: every entry simulated with blocking, then the universe and window masks, as `crypto_round2` does with the real
engine). `engine_report` re-runs a frozen YAML through the real engine for the demo account and the batch figures."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402
import evalr, sim, versions as V, neighbors as NB  # noqa: E402

from edgewise.backtest.montecarlo import monte_carlo  # noqa: E402

VAL_YEARS = (lib.CUT - lib.VAL_START).days / 365.25
MARKET_FEATS = ("b_", "br_")


def trades_in(P, v, win: str, cm: float = 1.0):
    tr = V.run(P, v, "full", cm, engine_equiv=True)
    i = tr["i"]
    m = P.X[v["uni"]][i] & V.lib_window(P, win)[i]
    return tr, m


def val_stats(P, v) -> dict:
    tr, m = trades_in(P, v, "val")
    s = evalr.full_stats(P, tr, m, VAL_YEARS)
    if s["n"] == 0:
        return s
    t2, m2 = trades_in(P, v, "val", 2.0)
    s["r_x2"] = float(t2["r"][m2].mean()) if m2.any() else float("nan")
    i = tr["i"][m]
    order = np.argsort(P.t[tr["k"][m]])
    r = tr["r"][m][order]
    mc = monte_carlo(pd.Series(r), 1.0)
    s["mc_dd95"] = mc["dd95_pct"]
    yr = P.year[i]
    s["by_year"] = {int(y): [int((yr == y).sum()), float(tr["r"][m][yr == y].mean())] for y in np.unique(yr)}
    return s


def train_stats_equiv(P, v) -> dict:
    tr, m = trades_in(P, v, "train")
    return evalr.full_stats(P, tr, m, 4.83 if v["uni"] != "perp" else 2.4)


def random_checks(P, v, n_draws: int = 200, seed: int = 7) -> dict:
    """Percentile of the version's validation mean R among `n_draws` random-entry draws with the same exits."""
    rng = np.random.default_rng(seed)
    tr, m = trades_in(P, v, "val")
    if m.sum() < 5:
        return {"any_day": None, "same_day": None}
    i_t = tr["i"][m]
    j_t = i_t - 1
    actual = float(tr["r"][m].mean())
    n = P.n
    sd_all = V.stop_dist(P, v, np.arange(n))
    xl, early = V.exit_arrays(P, v)
    tg = v.get("tgt")
    target = None if tg is None else {"type": tg[0], "value": tg[1]}
    X = P.X
    nxt_ok = np.r_[(X[v["uni"]] & P.in_val)[1:], False] & ~P.is_last & np.isfinite(sd_all) & (sd_all > 0)
    mk = np.ones(n, bool)  # the rule's market filter: its BTC / breadth conditions in the trigger
    for c in v["trig"]:
        if c[0].startswith(MARKET_FEATS):
            mk &= V.cond(X, c, None)
    elig = nxt_ok & mk
    elig_any = nxt_ok if not (~mk).any() else elig
    by_sym: dict[int, np.ndarray] = {}
    er = np.flatnonzero(elig)
    sc = P.symcode[er]
    for s in np.unique(sc):
        by_sym[int(s)] = er[sc == s]
    by_day: dict[int, np.ndarray] = {}
    dd = P.day[np.flatnonzero(nxt_ok)]
    nr = np.flatnonzero(nxt_ok)
    for dday in np.unique(dd):
        by_day[int(dday)] = nr[dd == dday]

    def one(j):
        r = sim.simulate(P, np.asarray([j]), sd_all, xl, v["ts"], v.get("man"), early, target, 1.0)["r"]
        return float(r[0]) if len(r) else np.nan

    any_means, same_means = [], []
    syms = P.symcode[j_t]
    for _ in range(n_draws):
        rs = []
        for s in syms:
            pool = by_sym.get(int(s))
            rs.append(one(int(rng.choice(pool))) if pool is not None and len(pool) else np.nan)
        any_means.append(np.nanmean(rs))
        rs = []
        for j, s in zip(j_t, syms):
            pool = by_day.get(int(P.day[j]))
            pool = pool[P.symcode[pool] != s] if pool is not None else None
            rs.append(one(int(rng.choice(pool))) if pool is not None and len(pool) else np.nan)
        same_means.append(np.nanmean(rs))
    return {"actual": actual, "any_day": float(np.mean(np.asarray(any_means) < actual)), "same_day": float(np.mean(np.asarray(same_means) < actual)),
            "any_mean": float(np.mean(any_means)), "same_mean": float(np.nanmean(same_means))}


def neighbour_check(P, v) -> dict:
    rs = []
    for w in NB.neighbors(v):
        w = {**w, "trig": [tuple(c) for c in w["trig"]], "conf": [tuple(c) for c in w["conf"]], "stop": tuple(w["stop"]),
             "xr": tuple(w["xr"]) if w["xr"] else None, "tgt": tuple(w["tgt"]) if w["tgt"] else None}
        if w.get("man") and w["man"].get("take_early"):
            w["man"] = {**w["man"], "take_early": {**w["man"]["take_early"], "rule": tuple(w["man"]["take_early"]["rule"])}}
        tr, m = trades_in(P, w, "val")
        rs.append(float(tr["r"][m].mean()) if m.any() else float("nan"))
    a = np.asarray(rs)
    return {"n": len(a), "min": float(np.nanmin(a)) if len(a) else None, "pos": int((a > 0).sum()), "median": float(np.nanmedian(a)) if len(a) else None}
