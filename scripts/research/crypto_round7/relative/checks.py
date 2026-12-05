"""Round 7 relative search: validation-window checks of a version. Engine-equivalent mode: every entry is simulated with
blocking over ALL bars, then the universe and window masks are applied (as crypto_round2 does with the real engine).
Also: random-entry checks (200 draws, 'any day' and 'same day'), one-step neighbours, BTC-regime split."""
from __future__ import annotations

import copy
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import evalr  # noqa: E402
import lib  # noqa: E402
import sim  # noqa: E402
import versions as V  # noqa: E402

from edgewise.backtest.montecarlo import monte_carlo  # noqa: E402

VAL_YEARS = (lib.CUT - lib.VAL_START).days / 365.25
MARKET_PREFIX = ("b_", "eb_", "ab_", "alt_")


def trades_in(P, v, win: str, cm: float = 1.0):
    tr = V.run(P, v, "full", cm, engine_equiv=True)
    i = tr["i"]
    m = P.X[v["uni"]][i] & V.lib_window(P, win)[i]
    if v.get("qv"):
        m &= P.X["qv30"][i - 1] >= v["qv"]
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
    s["mc_dd95"] = monte_carlo(pd.Series(r), 1.0)["dd95_pct"]
    yr = P.year[i]
    s["by_year"] = {int(y): [int((yr == y).sum()), float(tr["r"][m][yr == y].mean())] for y in np.unique(yr)}
    return s


def train_stats_equiv(P, v) -> dict:
    tr, m = trades_in(P, v, "train")
    return evalr.full_stats(P, tr, m, 4.83)


def market_mask(P, v) -> np.ndarray:
    mk = np.ones(P.n, bool)
    for c in list(v["trig"]) + list(v.get("conf") or []):
        if c[0].startswith(MARKET_PREFIX):
            mk &= V.cond(P.X, c, None)
    return mk


def random_checks(P, v, n_draws: int = 200, seed: int = 7) -> dict:
    """Percentile of the version's validation mean R among `n_draws` random-entry draws with the same exits and side."""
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
    fn = sim.simulate_short if v["side"] == "short" else sim.simulate
    X = P.X
    nxt_ok = np.r_[(X[v["uni"]] & P.in_val)[1:], False] & ~P.is_last & np.isfinite(sd_all) & (sd_all > 0)
    mk = market_mask(P, v)
    elig = nxt_ok & mk
    by_sym: dict[int, np.ndarray] = {}
    er = np.flatnonzero(elig)
    sc = P.symcode[er]
    for s in np.unique(sc):
        by_sym[int(s)] = er[sc == s]
    by_day: dict[int, np.ndarray] = {}
    nr = np.flatnonzero(nxt_ok)
    dd = P.day[nr]
    for dday in np.unique(dd):
        by_day[int(dday)] = nr[dd == dday]

    def one(j):
        r = fn(P, np.asarray([j]), _Const(sd_all[j], j), xl, v["ts"], v.get("man"), early, target, 1.0)["r"]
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
        for j, s in zip(j_t, syms, strict=True):
            pool = by_day.get(int(P.day[j]))
            pool = pool[P.symcode[pool] != s] if pool is not None else None
            rs.append(one(int(rng.choice(pool))) if pool is not None and len(pool) else np.nan)
        same_means.append(np.nanmean(rs))
    return {"actual": actual, "any_day": float(np.mean(np.asarray(any_means) < actual)),
            "same_day": float(np.mean(np.asarray(same_means) < actual)),
            "any_mean": float(np.mean(any_means)), "same_mean": float(np.nanmean(same_means))}


class _Const:
    def __init__(self, v: float, j: int) -> None:
        self.v, self.j = v, j

    def __getitem__(self, j: int) -> float:
        return self.v if j == self.j else float("nan")


# ── one-step neighbours ─────────────────────────────────────────────────────────────────────────────────────────
GRIDS = {"z": [1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0], "roc": [5, 10, 15, 20, 30, 40, 60, 90], "dd": [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.8],
         "sma": [0.05, 0.1, 0.2, 0.3, 0.4, 0.6], "adf": [-1.5, -2.0, -2.5, -3.0, -3.5, -4.0], "hl": [5, 10, 20, 40, 80],
         "cor": [0.5, 0.6, 0.7, 0.8, 0.9], "rsi": [25, 30, 35, 40, 50, 60, 65, 70, 75], "cl": [0.3, 0.4, 0.5, 0.6, 0.7],
         "rvol": [1.0, 1.5, 2.0, 3.0], "roc7": [10, 15, 20, 25, 30, 40], "hh": [0.05, 0.1, 0.2, 0.3, 0.5, 0.6], "z20": [1.0, 1.5, 2.0, 2.5]}
WINDOWS = {"z": [10, 20, 30, 45, 60, 90, 120, 180], "h": [30, 60, 120, 250], "r": [3, 5, 7, 10, 14], "dd": [10, 20, 30, 50, 100, 200],
           "up": [10, 20, 30, 50, 100, 200], "sma": [10, 20, 50, 100, 200], "roc": [1, 2, 3, 5, 7, 10, 14, 21, 30, 60, 90],
           "zp": [60, 120, 250]}
STOP = {"atr": [1.0, 1.5, 2.0, 3.0, 4.0, 5.0], "pct": [6, 8, 10, 12, 16, 20, 25], "low": [0.25, 0.5, 1.0, 1.5], "high": [0.25, 0.5, 1.0, 1.5]}
TS = [3, 5, 7, 10, 15, 20, 30, 45, 60]
RR = [1.5, 2.0, 3.0, 4.0]


def _adj(grid, x, d):
    k = int(np.argmin([abs(g - x) for g in grid])) + d
    return grid[k] if 0 <= k < len(grid) else None


def _split(f: str):
    """('z','b',30) for zb30 / ('h','k',60) / ('roc','b',7) / ('dd','K',50) / ('zp','',120) ..."""
    for p in ("roc", "sma", "padf", "phl", "pcor", "zp", "dd", "up", "z", "h", "r"):
        if f.startswith(p):
            rest = f[len(p):]
            if p in ("zp", "padf", "phl", "pcor"):
                return p, "", int(rest)
            if rest and rest[0] in "beKk" and rest[1:].isdigit():
                return p, rest[0], int(rest[1:])
    return None


def _step_cond(c, d):
    f, op, thr = c
    sp = _split(f)
    sign = -1 if thr < 0 else 1
    if sp and sp[0] in ("z", "h", "r", "zp"):
        nv = _adj(GRIDS["z"], abs(thr), d)
    elif sp and sp[0] == "roc":
        nv = _adj(GRIDS["roc"], abs(thr), d)
    elif sp and sp[0] in ("dd", "up", "sma") and abs(thr) > 0.001:
        nv = _adj(GRIDS["dd"] if sp[0] != "sma" else GRIDS["sma"], abs(thr), d)
    elif sp and sp[0] == "padf":
        nv = _adj(GRIDS["adf"], thr, d)
        return None if nv is None else [f, op, nv]
    elif sp and sp[0] == "phl":
        nv = _adj(GRIDS["hl"], thr, d)
        return None if nv is None else [f, op, nv]
    elif sp and sp[0] == "pcor":
        nv = _adj(GRIDS["cor"], thr, d)
        return None if nv is None else [f, op, nv]
    elif f == "rsi14":
        nv = _adj(GRIDS["rsi"], thr, d)
        return None if nv is None else [f, op, nv]
    elif f == "cl":
        nv = _adj(GRIDS["cl"], thr, d)
        return None if nv is None else [f, op, nv]
    elif f == "rvol20":
        nv = _adj(GRIDS["rvol"], thr, d)
        return None if nv is None else [f, op, nv]
    elif f.startswith(("hh", "ll")) and abs(thr) > 0.04:
        nv = _adj(GRIDS["hh"], abs(thr), d)
    else:
        return None
    return None if nv is None else [f, op, sign * nv]


def _step_window(c, d):
    f = c[0]
    sp = _split(f)
    if not sp or sp[0] in ("padf", "phl", "pcor"):
        return None
    kind, ref, n = sp
    grid = WINDOWS.get(kind)
    if grid is None:
        return None
    nn = _adj(grid, n, d)
    if nn is None:
        return None
    nf = f"{kind}{ref}{nn}" if kind != "zp" else f"zp{nn}"
    return [nf, c[1], c[2]]


def neighbors(v: dict) -> list[dict]:
    """Every version that differs from `v` by one parameter moved one grid step, both ways (threshold, window, stop,
    time stop, target). Only features that exist in the panel are kept."""
    out = []
    P = V.panel()
    for d in (-1, 1):
        for key in ("trig", "conf"):
            for k, c in enumerate(v.get(key) or []):
                for fn in (_step_cond, _step_window):
                    nc = fn(c, d)
                    if nc is not None and nc[0] in P.X and (fn is _step_cond or nc != c):
                        w = copy.deepcopy(v)
                        w[key][k] = nc
                        out.append(w)
        kind, val = v["stop"]
        nv = _adj(STOP[kind], val, d)
        if nv is not None:
            w = copy.deepcopy(v)
            w["stop"] = [kind, nv]
            out.append(w)
        nt = _adj(TS, v["ts"], d)
        if nt is not None:
            w = copy.deepcopy(v)
            w["ts"] = nt
            out.append(w)
        if v.get("tgt"):
            ng = _adj(RR, v["tgt"][1], d)
            if ng is not None:
                w = copy.deepcopy(v)
                w["tgt"] = [v["tgt"][0], ng]
                out.append(w)
        if v.get("xr") and v["xr"][0] == "f" and v["xr"][1] in P.X:
            f, op, thr = v["xr"][1:]
            nv2 = _adj([-1.0, -0.5, 0.0, 0.5, 1.0], thr, d)
            if nv2 is not None and _split(f) and _split(f)[0] in ("z", "h"):
                w = copy.deepcopy(v)
                w["xr"] = ["f", f, op, nv2]
                out.append(w)
    return out


def neighbour_check(P, v) -> dict:
    rs = []
    for w in neighbors(v):
        tr, m = trades_in(P, w, "val")
        rs.append(float(tr["r"][m].mean()) if m.sum() >= 10 else float("nan"))
    a = np.asarray(rs)
    return {"n": len(a), "min": float(np.nanmin(a)) if np.isfinite(a).any() else None, "pos": int((a > 0).sum()),
            "median": float(np.nanmedian(a)) if np.isfinite(a).any() else None, "rs": [round(x, 3) for x in rs]}


def regime_split(P, tr, m) -> dict:
    """Mean R by BTC regime on the entry bar's signal day: BTC above/below its 200-day average, and BTC 30-day change."""
    i = tr["i"][m] - 1
    r = tr["r"][m]
    up = P.X["b_up200"][i] > 0.5
    ch = P.X["b_roc30"][i]
    out = {}
    for name, mask in (("btc_up200", up), ("btc_below200", ~up), ("btc30_down10", ch < -10), ("btc30_flat", (ch >= -10) & (ch <= 10)),
                       ("btc30_up10", ch > 10)):
        out[name] = [int(mask.sum()), float(r[mask].mean()) if mask.any() else None]
    return out
