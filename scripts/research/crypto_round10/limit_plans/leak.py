"""Leak checks (design plans, every 10th intraday coin): the close rules B2 and B3 reading the NEXT bar's close must score
far better than the real rules, and the A1 btc gate read one day late (the day after the plan) is compared with the real
one. If the real versions scored like the leaked ones, the real code would be peeking."""
import json
from multiprocessing import Pool

import lib  # noqa: F401
import numpy as np
import pandas as pd
from lib import OUT, exit_args, plans, walk2

import gen
from walk import costs_cached


def work(coin: str) -> list[dict]:
    p = plans("intraday", "design", coin)
    w = pd.read_parquet(OUT / "walk_intraday_design" / f"{coin}.parquet")
    if p.empty:
        return []
    segs = gen.segments(coin, "1h")
    perp_c, spot_c = costs_cached(coin)
    out = []
    for r, x in zip(p.itertuples(index=False), w.itertuples(index=False)):
        assert r.t_open == x.t_open and r.side == x.side
        if not x.filled:
            continue
        B = gen.bars_of(segs[int(r.seg)][1], 3600)
        sgn = 1 if r.side == "long" else -1
        j = int(np.searchsorted(np.asarray(B.ts), x.fill_ts))
        c = perp_c if r.perp else spot_c
        row = {"side": r.side, "b2": x.b2_r1, "b3": x.b3_r1}
        for e in ("b2", "b3"):
            a = exit_args(e, None, x.far, x.fp, x.dist, sgn, r.target)
            row[f"{e}_leak"] = walk2(sgn, x.fp, j, r.stop, B=B, cost=c, dist=x.dist, leak=True, **a)["r"]
        out.append(row)
    return out


if __name__ == "__main__":
    coins = sorted(f.stem for f in (OUT / "walk_intraday_design").glob("*.parquet"))[::10]
    with Pool(3) as pool:
        rows = [r for rs in pool.map(work, coins) for r in rs]
    d = pd.DataFrame(rows)
    res = {"coins": len(coins), "fills": len(d)}
    for e in ("b2", "b3"):
        res[e] = {s: {"real": round(float(g[e].mean()), 4), "leak": round(float(g[f"{e}_leak"].mean()), 4)}
                  for s, g in d.groupby("side")}
    # A1 btc gate read one day late
    from cells import load
    a = load("intraday", "design")
    reg = pd.read_parquet(OUT / "regime_daily.parquet")[["close_ts", "btc_up", "btc_dn"]].sort_values("close_ts")
    late = reg.copy()
    late["close_ts"] = late["close_ts"] - 86400  # the next day's close, known one day too early
    b = pd.merge_asof(a.sort_values("t_dec")[["t_dec", "side", "filled", "prot_r1"]], late.rename(columns={"btc_up": "lu", "btc_dn": "ld"}),
                      left_on="t_dec", right_on="close_ts", direction="backward")
    f, fb = a[a["filled"]], b[b["filled"]]
    res["btc_gate"] = {"long_real": round(float(f[f.side.eq("long") & f.btc_up.astype(bool)]["prot_r1"].mean()), 4),
                       "long_leak": round(float(fb[fb.side.eq("long") & fb.lu.fillna(False).astype(bool)]["prot_r1"].mean()), 4),
                       "short_real": round(float(f[f.side.eq("short") & f.btc_dn.astype(bool)]["prot_r1"].mean()), 4),
                       "short_leak": round(float(fb[fb.side.eq("short") & fb.ld.fillna(False).astype(bool)]["prot_r1"].mean()), 4)}
    (OUT / "leak_check.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res))
