"""D-157's random-limit control (limits_hist/ctrl.py, same pools, same seeds, same draws) walked with round-10 exits, for
the exit versions that passed every design gate except the control (which ctrl.py stored for protect and hold only).

Usage: ctrl_exit.py <cell> <frac> <exit,exit,...>   (swing long only: the only kind and side that got this far)
Per plan K=200 control limits at the same bar: a pull drawn from D-157's pooled real pulls, not inside any level zone,
within MAX_PULL / MAX_AWAY, with the plan's own stop distance and target distance, the same order life; walked with
walk2. B3's "level" for a control limit is the plan's own zone depth moved with the limit (far - L kept).
`prot` is also run: it must equal D-157's stored c2_prot_r on the same plans (a check that the draws are the same).
"""
import glob
import json
import sys
import zlib
from multiprocessing import Pool

import lib  # noqa: F401
import numpy as np
import pandas as pd
from cells import load, masks
from lib import D157, OUT, exit_args, fill, plans, walk2

import gen
from edgewise.screener import limits
from walk import costs_cached

K = 200
KIND, SIDE = "swing", "long"


def pools() -> dict:
    files = sorted(glob.glob(str(D157 / "work1_swing_k1" / "*.parquet")))  # ctrl.py's own pool, in its own order
    allp = pd.concat([x for f in files if "pull" in (x := pd.read_parquet(f)).columns])[["side", "pull"]]
    return {s: allp.loc[allp.side == s, "pull"].to_numpy(float) for s in ("long", "short")}


def work(args):
    coin, keys, exits, pool = args
    p = plans(KIND, "design", coin)
    p = p[p["t_open"].isin(keys) & (p["side"] == SIDE)]
    if p.empty:
        return []
    segs = gen.segments(coin, "1d")
    perp_c, spot_c = costs_cached(coin)
    out = []
    for r in p.itertuples(index=False):
        sgn = 1
        rng = np.random.default_rng([zlib.crc32(coin.encode()), int(r.t_open), 0])
        zones = json.loads(r.zones)
        cap = min(limits.MAX_PULL, limits.MAX_AWAY * r.close / r.atr)
        u = rng.choice(pool, size=K * 4)
        u = u[u <= cap]
        price = r.close - sgn * u * r.atr
        bad = np.zeros(len(u), bool)
        for near, far in zones:
            bad |= (price >= min(near, far)) & (price <= max(near, far))
        ok = ~bad & (price - sgn * r.dist0 > 0)
        price = price[ok][:K]
        if len(price) < K:
            continue
        B = gen.bars_of(segs[r.seg][1], 3600)
        cost = perp_c if r.perp else spot_c
        expires = r.t_open + (1 + limits.VALID_BARS) * 86400
        depth = float(zones[0][1]) - r.L
        res = {e: np.zeros(K) for e in exits}
        filled = np.zeros(K)
        for d, L in enumerate(price):
            L = float(L)
            stop, target = L - sgn * r.dist0, L + sgn * r.rt
            f = fill(sgn, L, stop, target, int(r.j0), expires, B)
            if f is None:
                continue
            j, fp, dist = f
            filled[d] = 1
            for e in exits:
                a = exit_args(e, gen.GUARD, L + depth, fp, dist, sgn, target)
                res[e][d] = walk2(sgn, fp, j, stop, B=B, cost=cost, dist=dist, **a)["r"]
        out.append({"coin": coin, "t_open": int(r.t_open), "fill": filled.mean(), **{f"c_{e}": res[e] for e in exits}})
    return out


if __name__ == "__main__":
    cell, frac, exits = sys.argv[1], float(sys.argv[2]), sys.argv[3].split(",")
    d = load(KIND, "design")
    ds = d[d["side"] == SIDE]
    ds = ds[masks(ds, SIDE)[cell]]
    sel = ds[[(zlib.crc32(f"{c}|{t}|{SIDE}".encode()) % 10_000) < frac * 10_000 for c, t in zip(ds["coin"], ds["t_open"])]]
    pool = pools()[SIDE]
    jobs = [(c, set(g["t_open"].astype(int)), exits, pool) for c, g in sel.groupby("coin")]
    with Pool(3) as pp:
        rows = [x for xs in pp.map(work, jobs) for x in xs]
    c = pd.DataFrame(rows)
    real = sel.merge(c[["coin", "t_open"]], on=["coin", "t_open"])
    res = {"cell": cell, "frac": frac, "plans": len(c), "real_fills": int(real["filled"].sum())}
    draws = {}
    for e in exits:
        arr = np.stack(c[f"c_{e}"].to_numpy())  # plans x K
        rp = float(np.where(real["filled"], real[f"{e}_r1"].fillna(0.0), 0.0).mean())
        tot = arr.mean(axis=0)  # each draw's R a plan over all plans
        res[e] = {"real_r_plan": rp, "ctrl_r_plan": float(arr.mean()), "ctrl_r_fill": float(arr.sum() / (c["fill"].sum() * K)),
                  "draws_below_real": int((tot < rp).sum()), "draws": K}
        draws[e] = tot
    if "prot" in exits:  # same draws as D-157?
        m = real.merge(c[["coin", "t_open"]].assign(mine=[float(np.mean(x)) for x in c["c_prot"]]), on=["coin", "t_open"])
        m = m[m["c2_prot_r"].notna()]
        res["prot_check"] = {"plans": len(m), "max_abs_diff_vs_d157": float((m["mine"] - m["c2_prot_r"]).abs().max())}
    (OUT / f"ctrl_exit_{cell.replace('&', '+')}_{frac}.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res))
