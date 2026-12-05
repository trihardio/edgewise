"""IDX round 7: the ONE holdout look of each finalist the edge critic allowed (2026-12-05).

Reading fixed before the look (vault note 2026-12-05 IDX strategies round 7, trade anatomy, "Holdout reading,
tightened"): decided on 2015-2017 entries only (real open prices), on the median of 200 reorderings of same-day
entries, parent rerun the same way: median demo >= the parent's and median drawdown <= 1.25 x the parent's.
A limit-entry version is read without its touch-only fills (low at most one tick past the limit).
2009-2017 is printed but not used. Every trade of each run is saved to idx_round7_specs/holdout/.

  .venv/bin/python scripts/research/idx_round7_holdout.py
"""
from __future__ import annotations

import json
import random
import statistics as st
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import idx_round6_harness as h6

from edgewise.backtest import batch

SPECS = Path(__file__).resolve().parent / "idx_round7_specs"
LOOKS = [("idx-52w-high-hold-v8", "A20"), ("idx-52w-high-hold-alt-v3", "A20"), ("idx-turtle-breakout-sweep", "C25")]
CLEAN = int(pd.Timestamp("2015-01-01", tz="Asia/Jakarta").timestamp())


def tick(p: float) -> int:
    return 1 if p < 200 else 2 if p < 500 else 5 if p < 2000 else 10 if p < 5000 else 25


def no_touch(ts: list[dict]) -> list[dict]:
    """Drop limit fills where the fill bar's low went at most one tick past the limit (a fill at the open stays)."""
    out = []
    for t in ts:
        df = h6.bars(t["symbol"])
        i = df.index.as_unit("s").astype("int64").to_numpy().searchsorted(t["entry_time"])
        o, lo = df["open"].iat[i], df["low"].iat[i]
        if t["entry"] >= o - 1e-9 or lo < t["entry"] - tick(t["entry"]) + 1e-9:
            out.append(t)
    return out


def reorder(ts: list[dict], n: int = 200, seed: int = 7) -> tuple[float, float, float, float]:
    """Median and 5th-95th of the demo return, median drawdown, over n reorderings of same-day entries."""
    rng, syms, out = random.Random(seed), sorted({t["symbol"] for t in ts}), []
    for _ in range(n):
        m = dict(zip(syms, rng.sample(syms, len(syms)), strict=True))
        d = batch.demo_account([{**t, "symbol": m[t["symbol"]]} for t in ts], batch.IDX_EQUITY, 100, "idx") or {}
        out.append((d.get("return_pct", 0.0), d.get("max_drawdown_pct", 0.0)))
    r = sorted(x[0] for x in out)
    return st.median(r), r[n // 20], r[-n // 20], st.median(x[1] for x in out)


def show(label: str, ts: list[dict]) -> tuple[float, float]:
    f = h6.figures(ts, label)
    med, lo, hi, dd = reorder(ts)
    print(f"  {label:34} n {f['trades']:4} win {f['win']}% exp {f['exp_r']:+.3f}R pf {f['pf']} demo {f['demo']}% (dd {f['demo_dd']}%) "
          f"| reorder median {med:+.1f}% [{lo:+.1f}, {hi:+.1f}] dd {dd:.1f}%")
    return med, dd


if __name__ == "__main__":
    (SPECS / "holdout").mkdir(exist_ok=True)
    for stem, tag in LOOKS:
        runs = {}
        for name, path in (("parent", h6.ROOT / "strategies" / f"{stem}.yaml"), (tag, SPECS / f"{stem}--{tag}.yaml")):
            ts = [t for t in h6.trades(str(path)) if t["h"]]
            (SPECS / "holdout" / f"{stem}--{name}.json").write_text(json.dumps(ts))
            runs[name] = ts
        print(f"\n== {stem} {tag}")
        for name, ts in runs.items():
            show(f"2009-2017 {name} (not used)", ts)
        res = {}
        for name, ts in runs.items():
            clean = [t for t in ts if t["entry_time"] >= CLEAN]
            if name != "parent" and tag[0] == "C":
                show(f"2015-2017 {name}, every fill", clean)
                clean = no_touch(clean)
                name_ = f"2015-2017 {name}, no touch fills"
            else:
                name_ = f"2015-2017 {name}"
            res[name] = show(name_, clean)
        (pm, pdd), (vm, vdd) = res["parent"], res[tag]
        ok = vm >= pm and abs(vdd) <= 1.25 * abs(pdd)
        print(f"  VERDICT: median demo {vm:+.1f}% vs parent {pm:+.1f}%, drawdown {vdd:.1f}% vs limit {1.25 * abs(pdd):.1f}% -> {'ADOPT' if ok else 'NOT ADOPTED'}")
