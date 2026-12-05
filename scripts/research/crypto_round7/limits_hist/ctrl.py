"""Pass 2: control 2, a limit that is not at a level, drawn K times per plan.

Usage: ctrl.py <intraday|swing> <k> <fraction>
Each plan of pass 1 (a random `fraction` of them, picked by a hash of coin, time and side) gets K=200 control limits at
the same bar, with the plan's own stop distance and target distance (so the same risk and R target) but a different price:
a pull (ATRs from the bar's close) drawn from the real pulls of that kind and side (the pooled `pull` column of pass 1), not
inside the zone of any level `limits.levels()` lists on that bar, within the live bounds (MIN_PULL..MAX_PULL, and
MAX_AWAY of the price). The control order waits VALID_BARS bars and is walked by the same engine as the plan, exit style
(a) hold and (b) protect. Output per plan: mean R (unfilled 0) and fill share over its K draws; per side and group (all, each year,
2024-07 on) the K draw totals, to see how far the real plans sit from the random-limit distribution.
"""
import glob
import json
import sys
import zlib
from bisect import bisect_left
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I drops the script folder
import numpy as np
import pandas as pd
from common import OUT, TF_S
from engine import run_limit
from gen import GUARD, MEMBERS, bars_of, costs_of, segments

from edgewise.screener import limits

K = 200
T0724 = pd.Timestamp("2024-07-01", tz="UTC").timestamp()
YEARS = list(range(2020, 2027))  # groups: 0 = all, 1..7 = the years, 8 = 2024-07 on


def groups(year: int, t_dec: float) -> list[int]:
    return [0, 1 + YEARS.index(year)] + ([8] if t_dec >= T0724 else [])


def work(args: tuple) -> tuple[str, dict, pd.DataFrame]:
    coin, kind, k, frac, pools = args
    plans = pd.read_parquet(OUT / f"work1_{kind}_k{k}" / f"{coin}.parquet")  # a coin with no plan has an empty file
    if plans.empty:
        return coin, {st: {"r": np.zeros((2, 9, K)), "fill": np.zeros((2, 9, K)), "n": np.zeros((2, 9))} for st in ("hold", "prot")}, pd.DataFrame()
    sel = [r for r in plans.itertuples() if (zlib.crc32(f"{r.coin}|{r.t_open}|{r.side}".encode()) % 10_000) < frac * 10_000]
    agg = {st: {"r": np.zeros((2, 9, K)), "fill": np.zeros((2, 9, K)), "n": np.zeros((2, 9))} for st in ("hold", "prot")}
    out = []
    if not sel:
        return coin, agg, pd.DataFrame()
    step = TF_S[limits.PLAN_TF[kind]]
    Bhs = [bars_of(dh, 3600) for _, dh in segments(coin, limits.PLAN_TF[kind])]  # one walk series per stretch between series breaks
    perp_c, spot_c, _ = costs_of(coin)
    for r in sel:
        sgn = 1 if r.side == "long" else -1
        si = 0 if sgn > 0 else 1
        rng = np.random.default_rng([zlib.crc32(coin.encode()), int(r.t_open), 0 if sgn > 0 else 1])
        zones = json.loads(r.zones)
        cap = min(limits.MAX_PULL, limits.MAX_AWAY * r.close / r.atr)
        u = rng.choice(pools[(kind, r.side)], size=K * 4)
        u = u[u <= cap]
        price = r.close - sgn * u * r.atr
        bad = np.zeros(len(u), bool)
        for near, far in zones:
            bad |= (price >= min(near, far)) & (price <= max(near, far))
        ok = ~bad & (price - sgn * r.dist0 > 0)
        price = price[ok][:K]
        if len(price) < K:
            continue
        cost = perp_c if r.perp else spot_c
        expires = r.t_open + (1 + limits.VALID_BARS) * step
        g = groups(int(r.year), r.t_dec)
        res = {}
        for st, guard in (("hold", None), ("prot", GUARD)):
            rr = np.zeros(K)
            ff = np.zeros(K)
            for d, L in enumerate(price):
                o = run_limit(sgn, float(L), float(L - sgn * r.dist0), float(L + sgn * r.rt), int(r.j0), expires, Bhs[r.seg], cost, guard)
                if o["filled"]:
                    rr[d], ff[d] = o["r"], 1.0
            for gi in g:
                agg[st]["r"][si, gi] += rr
                agg[st]["fill"][si, gi] += ff
                agg[st]["n"][si, gi] += 1
            res[st] = (rr.mean(), ff.mean())
        out.append({"coin": coin, "side": r.side, "t_open": r.t_open, "c2_hold_r": res["hold"][0], "c2_hold_fill": res["hold"][1],
                    "c2_prot_r": res["prot"][0], "c2_prot_fill": res["prot"][1]})
    return coin, agg, pd.DataFrame(out)


if __name__ == "__main__":
    kind, k, frac = sys.argv[1], int(sys.argv[2]), float(sys.argv[3])
    files = sorted(glob.glob(str(OUT / f"work1_{kind}_k{k}" / "*.parquet")))
    allp = pd.concat([x for f in files if "pull" in (x := pd.read_parquet(f)).columns])[["side", "pull"]]
    pools = {(kind, s): allp.loc[allp.side == s, "pull"].to_numpy(float) for s in ("long", "short")}
    coins = [Path(f).stem for f in files]
    tot = {st: {"r": np.zeros((2, 9, K)), "fill": np.zeros((2, 9, K)), "n": np.zeros((2, 9))} for st in ("hold", "prot")}
    per = []
    with Pool(7) as pool:
        for n, (coin, agg, df) in enumerate(pool.imap_unordered(work, [(c, kind, k, frac, pools) for c in coins]), 1):
            for st in tot:
                for key in tot[st]:
                    tot[st][key] += agg[st][key]
            per.append(df)
            if n % 50 == 0 or n == len(coins):
                print(f"{n}/{len(coins)}", flush=True)
    pd.concat(per).to_parquet(OUT / f"ctrl2_{kind}_k{k}_plans.parquet")
    np.savez(OUT / f"ctrl2_{kind}_k{k}_draws.npz", **{f"{st}_{key}": tot[st][key] for st in tot for key in tot[st]})
