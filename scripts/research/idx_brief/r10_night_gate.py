# ruff: noqa  (exploratory research script, kept as the record of what was tested; see RESEARCH_LOG.md)
"""Do the picks behave differently after different US nights? In-sample table, then the same split out of sample.

Run: .venv/bin/python -W ignore scripts/research/idx_brief/r10_night_gate.py
The US close is known before the IDX open, so a rule "skip the picks after a bad night" uses nothing from the future.
"""
import warnings

warnings.filterwarnings("ignore")
import pandas as pd

from edgewise.brief import backtest as T
from edgewise.brief import build as B

ctx = B.Context.load()
res = T.run(ctx, T.IS_START, None)
pk = res["picks"]
pk = pk[pk["filled"]].copy()
pk["spx"] = pk["date"].map(ctx.night["spx"])
pk["fresh"] = pk["date"].map(ctx.night["fresh"])
pk["period"] = (pk["date"] > pd.Timestamp(T.IS_END)).map({False: "in-sample", True: "out-of-sample"})
for period in ("in-sample", "out-of-sample"):
    print(f"\n== {period} ==")
    for kind in ("intraday", "swing"):
        for cost in ("base", "fees_only"):
            t = pk[(pk["period"] == period) & (pk["kind"] == kind) & (pk["cost"] == cost) & pk["fresh"]]
            cells = []
            for lo, hi, words in B.NIGHT_BUCKETS:
                g = t[(t["spx"] > lo) & (t["spx"] <= hi)]
                cells.append(f"{words[:22]:22s} n {len(g):4d} win {100 * (g['ret'] > 0).mean():4.1f}% R {g['r'].mean():+.2f}")
            print(f"{kind:8s} {cost:9s} | " + " | ".join(cells))
