"""Tables for "Crypto intraday, one more try" (2026-11-28) from the cached trades of the one look (no new runs, no new
look): design / PIT / holdout results, the holdout without its best 5% of coins, and the overlap with Donchian v3
(share of the candidate's trades that start inside a v3 trade on the same coin, and the expectancy inside / outside).
Writes data/results/research/crypto_intraday/final.json.

  .venv/bin/python -I scripts/research/crypto_intraday_report.py
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import crypto_round2 as h
import crypto_round2_report as rep

SPEC = h.ROOT / "scripts/research/crypto_intraday_specs/a0_base.yaml"
OUT = h.ROOT / "data/results/research/crypto_intraday/final.json"


def inside_mask(a, b):
    """Per 1x trade of `a`: does its entry fall inside a 1x trade of `b` on the same coin (rep.inside, per row)."""
    b1 = b[~b["x2"]]
    return a.apply(lambda x: bool(((b1["symbol"] == x["symbol"]) & (b1["entry_time"] <= x["entry_time"])
                                   & (b1["exit_time"] >= x["entry_time"])).any()), axis=1)


def main() -> None:
    coins, start = h.seen_of(SPEC.stem, "intraday")
    members = h.pit.pit_members()
    t = h.all_trades(str(SPEC), "intraday", sorted(coins | {s for v in members.values() for s in v}), "2017-08-01")
    seen, mem = h.seen_mask(t, coins, start), h.member_mask(t, members)
    sets = {"design": t[seen & mem], "pit": t[mem], "holdout": t[mem & ~seen]}
    full = (h.SEEN_END - h.ARCHIVE_START).days / 365.25
    res = {"design": h.evaluate(sets["design"], t[seen], "intraday", (h.SEEN_END - start).days / 365.25)}
    for k in ("pit", "holdout"):
        res[k] = h.evaluate(sets[k], sets["design"], "intraday", full)
    hold = sets["holdout"]
    by_coin = hold[~hold["x2"]].groupby("symbol")["r"].sum().sort_values(ascending=False)
    drop = list(by_coin.index[: math.ceil(0.05 * len(by_coin))])
    res["holdout_wo_best5pct"] = h.evaluate(hold[~hold["symbol"].isin(drop)], sets["design"], "intraday", full)
    v3, _, _ = rep.sets_of("crypto-trend-donchian-v3")
    over = {}
    for k in ("pit", "holdout"):
        one = sets[k][~sets[k]["x2"]]
        m = inside_mask(one, v3["pit"])
        over[k] = {"share_inside_v3_pct": round(100 * m.mean(), 1),
                   "inside": {"n": int(m.sum()), "exp_r": round(float(one[m]["r"].mean()), 3)},
                   "outside": {"n": int((~m).sum()), "exp_r": round(float(one[~m]["r"].mean()), 3)}}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"spec": str(SPEC.relative_to(h.ROOT)), "res": res, "dropped_best_coins": drop,
                               "overlap_v3": over}, default=str, indent=1))
    for k, r in res.items():
        print(f"{k:20s} n {r['trades']} ({r['per_year']}/y) win {r['win_pct']} exp {r['exp_r']} pf {r['pf']} "
              f"x2 {r['x2_r']} demo {r['demo_pct']} dd {r['demo_dd']} avgwin {r['avg_win_pct']} hit {r['hit_pct']} "
              f"{r['grade']} ({r['score']}) coins {r['coins']}")
    print("dropped", drop)
    print("overlap", json.dumps(over))


if __name__ == "__main__":
    main()
