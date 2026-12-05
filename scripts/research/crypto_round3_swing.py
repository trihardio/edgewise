"""Crypto round 3, daily strategies: the eight exit plans on round 2's archive and its design set (no holdout here).

Protocol: vault/30-Research/2026-11-29 Crypto strategies round 3, managed exits.md. Each plan is written as a copy of the
parent YAML with only `exit.manage` changed, then run and graded by crypto_round2's own functions.

  .venv/bin/python -I scripts/research/crypto_round3_swing.py strategies/crypto-trend-donchian-v3.yaml ...
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import crypto_round2 as r2

PLANS_SPLIT = pd.Timestamp("2023-01-01", tz="UTC")


def variant(parent: Path, plan: str, manage: dict | None) -> Path:
    d = yaml.safe_load(parent.read_text(encoding="utf-8"))
    d["name"] = f"{d['name']} [{plan}]"
    d["exit"] = {k: v for k, v in d["exit"].items() if k != "manage"} | ({"manage": manage} if manage else {})
    out = r2.ROOT / "data" / "results" / "research" / "crypto_round3" / "specs" / f"{parent.stem}__{plan}.yaml"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(yaml.safe_dump(d, sort_keys=False, allow_unicode=True), encoding="utf-8")
    return out


def main() -> None:
    from crypto_round3 import (
        PLANS,  # imported here: it swaps btc()'s bars for the perp archive, round 2 needs spot
    )

    r2.expr._btc_bars = r2._btc_bars
    members = r2.pit.pit_members()
    for p in map(Path, sys.argv[1:]):
        coins, start = r2.seen_of(p.stem, "swing")
        span = (r2.SEEN_END - start).days / 365.25
        print(p.stem, flush=True)
        for plan, manage in PLANS.items():
            t = r2.all_trades(str(variant(p, plan, manage)), "swing", sorted(coins), "2017-08-01")
            if t.empty:
                print(f"  {plan:8s} no trades")
                continue
            t = t[r2.seen_mask(t, coins, start) & r2.member_mask(t, members)]
            v = r2.evaluate(t, t, "swing", span)
            one = t[~t["x2"]]
            h = [round(float(x.mean()), 3) if len(x) else None
                 for x in (one[one["entry_time"] < PLANS_SPLIT]["r"], one[one["entry_time"] >= PLANS_SPLIT]["r"])]
            print(f"  {plan:8s} n {v['trades']:4d} ({v['per_year']:5}/y) win {v['win_pct']}% R {v['exp_r']} halves {h} pf {v['pf']} "
                  f"x2 {v['x2_r']} demo {v['demo_pct']}% dd {v['demo_dd']} avgwin {v['avg_win_pct']}% {v['grade']} ({v['score']})", flush=True)


if __name__ == "__main__":
    main()
