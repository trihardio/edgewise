"""Early exits on the bot's level-limit plans (PREREG.md): every fill of D-157's stored plans, walked with the bot's
exits today (stop, target, forward_bot.protect) and with each early rule on top.

Usage: run_walk.py <intraday|swing> <design|holdout> [max_coins]
Per fill: the baseline walk (round 10's walk2 with the protect guard) must equal round 10's stored prot_r1. Each rule is
decided by edgewise.forwardtest.early.Tracker on the setup's own closes (1h intraday; 1d swing = the 1h bar that ends the
UTC day); when one fires before the baseline's exit bar, the fill is walked again with a close forced at that bar's close
(walk2's b2 with an infinite bar, so the exit is at the next bar's open, slipped). The Tracker reads bars only, so a rule
that has not fired by the baseline exit cannot change the result.
"""
from __future__ import annotations

import json
import math
import sys
import time
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
R10 = HERE.parent / "crypto_round10" / "limit_plans"
for _p in (R10, HERE.parent / "crypto_round7" / "limits_hist", HERE.parent):  # round 10 lib, gen and engine, pit data
    sys.path.insert(0, str(_p))
import gen
import lib
import numpy as np
import pandas as pd
from lib import CUT, plans, scaled, walk2

from edgewise.forwardtest.early import EMA, Tracker
from edgewise.screener import limits

OUT = lib.ROOT / "data" / "results" / "research" / "early_exits"
INF = math.inf

# PREREG.md versions. Per kind: (id, rules)
STALE = {"intraday": ((6, 0.0), (12, 0.25)), "swing": ((3, 0.0), (5, 0.25))}


def versions(kind: str) -> dict[str, dict]:
    (n1, x1), (n2, x2) = STALE[kind]
    return {"A1": {"thesis": {"edge": "far"}}, "A2": {"thesis": {"edge": "mid"}},
            "B1": {"stale": {"bars": n1, "min_r": x1}}, "B2": {"stale": {"bars": n2, "min_r": x2}},
            "C1": {"giveback": {"at_r": 0.5, "to_r": 0.0}}, "C2": {"giveback": {"at_r": 1.0, "to_r": 0.25}},
            "E1": {"regime": {}}, "F1": {"fade": {"after_r": 1.0, "closes": 2}},
            "F2": {"fade": {"after_r": 0.5, "closes": 3}}, "G1": {"funding": {"min_r": 0.1}}}


def btc_map(tf: str) -> dict[int, tuple[float, float]]:
    b = gen.frame("BTCUSDT", tf)["close"]
    e = b.ewm(span=EMA, adjust=False).mean()
    return dict(zip(b.index.as_unit("s").asi8.tolist(), zip(b.tolist(), e.tolist(), strict=True), strict=True))


def costs_cached(spot: str):
    sys.path.insert(0, str(R10))
    import walk as r10walk  # round 10's cached-cost reader (no network)
    return r10walk.costs_cached(spot)


def decisions(B, j0: int, jx: int, kind: str):
    """Yield (j, high, low, close, open stamp of the decision bar) for each close of the setup's bar from the fill bar
    up to (not including) the baseline exit bar jx."""
    ts, h, l, c = B.ts, B.h, B.l, B.c
    if kind == "intraday":
        for j in range(j0, min(jx, len(ts))):
            yield j, h[j], l[j], c[j], ts[j]
        return
    day = ts[j0] // 86400 * 86400
    hi, lo = -INF, INF
    for j in range(j0, min(jx, len(ts))):
        d0 = ts[j] // 86400 * 86400
        if d0 != day:  # a day with its last hour missing: its close is never seen, start the new day
            day, hi, lo = d0, -INF, INF
        hi, lo = max(hi, h[j]), min(lo, l[j])
        if (ts[j] + 3600) % 86400 == 0:
            yield j, hi, lo, c[j], day
            hi, lo = -INF, INF


def first_fire(rules: dict, sgn: int, fp: float, dist: float, zone, B, j0: int, jx: int, kind: str, btc, cost) -> int | None:
    t = Tracker("long" if sgn > 0 else "short", fp, dist, rules, "1h" if kind == "intraday" else "1d", zone, False)
    need_btc, need_f = "regime" in rules, "funding" in rules
    t_in = B.ts[j0]
    for j, hi, lo, c, stamp in decisions(B, j0, jx, kind):
        bb = btc.get(stamp) if need_btc else None
        fr = sgn * fp * cost.fund(t_in, B.ts[j] + 3600) / dist if need_f else 0.0
        if t.bar(hi, lo, c, bb, fr):
            return j
    return None


def work(args):
    coin, kind, part = args
    dest = OUT / f"{kind}_{part}" / f"{coin}.parquet"
    if dest.exists():
        return coin, json.loads(dest.with_suffix(".json").read_text())
    t0 = time.time()
    w = pd.read_parquet(lib.OUT / f"walk_{kind}_{part}" / f"{coin}.parquet")
    p = plans(kind, part, coin)
    chk = {"fills": 0, "base_eq": 0, "base_maxdiff": 0.0}
    rows = []
    if len(w):
        assert len(w) == len(p) and (w["t_open"].to_numpy() == p["t_open"].to_numpy()).all() and (
            w["side"].to_numpy() == p["side"].to_numpy()).all(), coin
        segs = gen.segments(coin, limits.PLAN_TF[kind])
        perp_c, spot_c = costs_cached(coin)
        cst = {True: (perp_c, scaled(perp_c, 2.0)), False: (spot_c, scaled(spot_c, 2.0))}
        btc = btc_map("1h" if kind == "intraday" else "1d")
        vers = versions(kind)
        if part == "holdout":  # one look, the design candidate only (PREREG.md)
            cand = json.loads((OUT / f"verdict_{kind}_design.json").read_text())["candidate"]
            vers = {cand: vers[cand]}
        cache = {}
        for r, q in zip(w.itertuples(index=False), p.itertuples(index=False), strict=True):
            if not r.filled:
                continue
            seg = int(q.seg)
            if seg not in cache:
                cache = {seg: gen.bars_of(segs[seg][1], 3600)}
            B = cache[seg]
            j0 = int(np.searchsorted(B.ts, r.fill_ts))
            assert B.ts[j0] == r.fill_ts
            sgn = 1 if r.side == "long" else -1
            c1, c2 = cst[bool(r.perp)]
            zone = json.loads(q.zones)[0]
            base = walk2(sgn, r.fp, j0, r.stop, target=r.target, dist=r.dist, B=B, cost=c1, guard=gen.GUARD)
            d = abs(base["r"] - r.prot_r1)
            chk["fills"] += 1
            chk["base_eq"] += int(d < 1e-9)
            chk["base_maxdiff"] = max(chk["base_maxdiff"], float(d))
            jx = base["exit_j"]
            row = {"coin": coin, "side": r.side, "year": int(r.year), "t_dec": int(r.t_dec), "fill_ts": int(r.fill_ts),
                   "perp": bool(r.perp), "base_r1": base["r"], "base_r2": r.prot_r2, "base_x": int(base["exit_ts"]),
                   "base_why": int(base["reason"])}
            for v, rules in vers.items():
                jf = first_fire(rules, sgn, r.fp, r.dist, zone, B, j0, jx, kind, btc, c1)
                if jf is None or jf >= jx:
                    row |= {f"{v}_r1": base["r"], f"{v}_r2": r.prot_r2, f"{v}_x": int(base["exit_ts"]), f"{v}_f": False}
                    continue
                o1 = walk2(sgn, r.fp, j0, r.stop, target=r.target, dist=r.dist, B=B, cost=c1, guard=gen.GUARD,
                           b2=(jf - j0, INF))
                o2 = walk2(sgn, r.fp, j0, r.stop, target=r.target, dist=r.dist, B=B, cost=c2, guard=gen.GUARD,
                           b2=(jf - j0, INF))
                row |= {f"{v}_r1": o1["r"], f"{v}_r2": o2["r"], f"{v}_x": int(o1["exit_ts"]), f"{v}_f": o1["reason"] == 3}
            rows.append(row)
    dest.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_parquet(dest)
    chk["seconds"] = round(time.time() - t0, 1)
    dest.with_suffix(".json").write_text(json.dumps(chk))
    return coin, chk


if __name__ == "__main__":
    kind, part = sys.argv[1], sys.argv[2]
    assert part in ("design", "holdout")
    if part == "holdout":
        v = json.loads((OUT / f"verdict_{kind}_design.json").read_text())  # frozen before any holdout read
        assert v["candidate"], f"no {kind} design candidate: the holdout is not read"
    assert CUT == int(pd.Timestamp("2024-07-01", tz="UTC").timestamp())
    k = 24 if kind == "intraday" else 1
    coins = sorted(f.stem for f in (lib.D157 / f"work1_{kind}_k{k}").glob("*.parquet"))
    if len(sys.argv) > 3:
        cap = int(sys.argv[3])
        coins = coins[::max(1, len(coins) // cap)][:cap]
    tot: dict = {}
    t0 = time.time()
    with Pool(3) as pool:
        for n, (c, chk) in enumerate(pool.imap_unordered(work, [(c, kind, part) for c in coins]), 1):
            for kk, v in chk.items():
                tot[kk] = max(tot.get(kk, 0), v) if "maxdiff" in kk else tot.get(kk, 0) + v
            if n % 50 == 0 or n == len(coins):
                print(f"{n}/{len(coins)} {time.time() - t0:.0f}s", flush=True)
    (OUT / f"check_{kind}_{part}.json").write_text(json.dumps(tot, indent=1))
    print(json.dumps(tot))
