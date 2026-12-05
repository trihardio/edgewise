"""Listing search, stage 2: validation (entries 2022-08-01 .. 2024-06-30) of training survivors, the robustness checks and
the two random checks. Validation numbers only ever pick survivors; nothing is tuned here.

Checks (protocol, round 7): t >= 2.5 on mean R by entry day, positive in each validation year, positive one step away
(each parameter moved one grid step), without its best 3 coins, without its best 3 months, positive at 2x costs;
random checks with the same exits, 200 draws each, the version must beat >= 95% of both:
  any day   same coin, a random day inside the rule's market filter (perp exists, BTC regime if the rule has one) and
            inside the validation window, any listing age
  same day  a random other coin that is eligible on the same entry day (same market filter), any listing age
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import sim  # noqa: E402
import space  # noqa: E402

EPOCH = pd.Timestamp("1970-01-01", tz="UTC")
V0 = (lib.VAL_START - EPOCH).days
V1 = (lib.VAL_END - EPOCH).days


def run(P, v: dict, cost_mult: float = 1.0, real_funding: bool = False, sig=None, dist=None, one=True):
    if sig is None:
        sig, dist = space.signals(P, v)
        sig = sig[(P.day[sig] >= V0) & (P.day[sig] <= V1)]
    if not len(sig):
        return {"i": np.zeros(0, np.int64), "k": np.zeros(0, np.int64), "r": np.zeros(0), "why": np.zeros(0, np.int8)}
    tg = tuple(v["tgt"]) if v.get("tgt") else None
    return sim.simulate(P, sig, v["side"], dist, v["hold"], tg, v.get("man"), None, cost_mult, real_funding, one)


def t_by_day(P, i, r):
    g = pd.Series(r).groupby(P.day[i]).mean()
    return float(g.mean() / (g.std(ddof=1) / np.sqrt(len(g)))) if len(g) >= 3 and g.std(ddof=1) > 0 else float("nan")


def summary(P, v: dict) -> dict:
    a = run(P, v)
    n = len(a["r"])
    if n < 5:
        return {"n": n}
    r, i = a["r"], a["i"]
    r2 = run(P, v, 2.0)["r"]
    rf = run(P, v, 1.0, True)["r"]
    yrs = P.year[i]
    py = {int(y): (int((yrs == y).sum()), round(float(r[yrs == y].mean()), 3)) for y in np.unique(yrs)}
    w, lo = r[r > 0], r[r <= 0]
    return {"n": n, "coins": int(len(set(P.sym[i]))), "days": int(len(set(P.day[i]))), "avg_r": round(float(r.mean()), 4),
            "win": round(100 * len(w) / n, 1),
            "be_win": round(100 * -lo.mean() / (w.mean() - lo.mean()), 1) if len(w) and len(lo) and w.mean() > lo.mean() else None,
            "t": round(t_by_day(P, i, r), 3), "r2x": round(float(r2.mean()), 4), "r_fund": round(float(rf.mean()), 4),
            "by_year": py, "years_ok": all(py.get(y, (0, 0))[0] >= 3 and py[y][1] > 0 for y in (2022, 2023, 2024))}


def without_best(P, a, k_coins=3, k_months=3) -> dict:
    r, i = a["r"], a["i"]
    df = pd.DataFrame({"r": r, "sym": P.sym[i], "m": P.month[i]})
    out = {}
    for key, k in (("sym", k_coins), ("m", k_months)):
        top = df.groupby(key).r.sum().nlargest(k).index
        out[f"wo_best{k}_{key}"] = round(float(df[~df[key].isin(top)].r.mean()), 4) if (~df[key].isin(top)).any() else float("nan")
    return out


GRIDS = {"a": space.A_START, "w": space.A_WIDTH, "hold": space.HOLD}


def neighbors(v: dict) -> list[dict]:
    """Every version with one parameter moved one grid step (both directions)."""
    out = []

    def step(grid, x):
        k = grid.index(x) if x in grid else int(np.argmin([abs(g - x) for g in grid]))
        return [grid[j] for j in (k - 1, k + 1) if 0 <= j < len(grid)]
    for key in ("a", "w", "hold"):
        for x in step(GRIDS[key], v[key]):
            out.append({**v, key: x})
    if "roc" in v:
        n, op, x = v["roc"]
        out += [{**v, "roc": [m, op, x]} for m in step(space.ROC_N, n)] + [{**v, "roc": [n, op, y]} for y in step(space.ROC_X, x)]
    if "off" in v:
        n, y, kd = v["off"]
        out += [{**v, "off": [m, y, kd]} for m in step(space.OFF_N, n)] + [{**v, "off": [n, z, kd]} for z in step(space.OFF_Y, y)]
    s = v["stop"]
    if s[0] == "pct":
        out += [{**v, "stop": ["pct", float(x)]} for x in step(space.STOP_PCT, s[1])]
    elif s[0] == "atr":
        out += [{**v, "stop": ["atr", float(x)]} for x in step(space.STOP_ATR, s[1])]
    else:
        out += [{**v, "stop": ["swing", x, s[2]]} for x in step(space.STOP_SW, s[1])] + \
               [{**v, "stop": ["swing", s[1], x]} for x in step(space.SW_BUF, s[2])]
    if v.get("tgt"):
        out += [{**v, "tgt": ["rr", float(x)]} for x in step([2, 3, 4], v["tgt"][1])]
    return out


def neighbor_check(P, v: dict) -> dict:
    res = []
    for nb in neighbors(v):
        r = run(P, nb)["r"]
        res.append(float(r.mean()) if len(r) >= 5 else float("nan"))
    ok = [x for x in res if x == x]
    return {"nb_n": len(res), "nb_pos": int(sum(x > 0 for x in ok)), "nb_min": round(min(ok), 4) if ok else None,
            "nb_ok": bool(ok) and all(x > 0 for x in ok)}


def market_filter(P, v: dict) -> np.ndarray:
    """Eligible rows for the random checks: the perp exists, the BTC regime of the rule (if any), inside validation."""
    m = P.perp_ok & (P.day >= V0) & (P.day <= V1) & ~P.is_last
    if "btc" in v:
        X = P.X
        m &= {"up200": X["b_up200"] == 1, "dn200": X["b_up200"] == 0, "up50": X["b_up50"] == 1, "dn50": X["b_up50"] == 0,
              "m20up": X["b_roc20"] > 0, "m20dn": X["b_roc20"] < 0, "crash7": X["b_roc7"] < -8}[v["btc"]]
    return m


def random_checks(P, v: dict, draws: int = 200, seed: int = 0, base: dict | None = None, mf: np.ndarray | None = None) -> dict:
    a = base or run(P, v)
    # stop distance for every row, with no entry filter, from the version's own stop recipe
    free = {k: x for k, x in v.items() if k not in ("roc", "off", "trig", "btc")}
    free.update({"a": 0, "w": 10**6, "clock": "spot"})
    sig_all, dist = space.signals(P, free)
    ok = np.zeros(P.n, bool)
    ok[sig_all] = True
    elig = (mf if mf is not None else market_filter(P, v)) & ok
    rows_by_seg: dict[int, np.ndarray] = {}
    idx = np.flatnonzero(elig)
    for s, grp in pd.Series(idx).groupby(P.seg[idx]):
        rows_by_seg[s] = grp.to_numpy()
    rows_by_day: dict[int, np.ndarray] = {}
    for d, grp in pd.Series(idx).groupby(P.day[idx]):
        rows_by_day[d] = grp.to_numpy()
    rng = np.random.default_rng(seed)
    own = a["i"] - 1                                           # signal bars of the strategy's own trades
    own_seg, own_day, own_sym = P.seg[own], P.day[own], P.sym[own]
    out = {}
    strat = float(a["r"].mean())
    for name in ("any", "same"):
        means = []
        for _ in range(draws):
            picks = []
            for sg, dy, sy in zip(own_seg, own_day, own_sym):
                pool = rows_by_seg.get(sg) if name == "any" else rows_by_day.get(dy)
                if pool is None or not len(pool):
                    continue
                if name == "same":
                    pool = pool[P.sym[pool] != sy]
                    if not len(pool):
                        continue
                picks.append(pool[rng.integers(len(pool))])
            if not picks:
                continue
            r = run(P, v, sig=np.asarray(sorted(picks)), dist=dist, one=False)["r"]
            means.append(float(r.mean()))
        means = np.asarray(means)
        out[f"{name}_pct"] = round(100 * float((means < strat).mean()), 1) if len(means) else None
        out[f"{name}_rand_mean"] = round(float(means.mean()), 4) if len(means) else None
    return out
