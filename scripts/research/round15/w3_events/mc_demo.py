"""Monte Carlo (5,000 day-clustered draws) and the demo account for Part A's cells on validation (2023+), 1x and 2x.
  .venv/bin/python -I scripts/research/round15/w3_events/mc_demo.py
"""
import json
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lib  # noqa: E402


def main():
    T = pd.read_csv(HERE / "out" / "partA_trades.csv", parse_dates=["t", "entry_time", "exit_time", "day"])
    full = T[T.k == 1].groupby(["sym", "t"]).cell.nunique()
    keep = full[full == full.max()].index
    T = T.set_index(["sym", "t"]).loc[lambda d: d.index.isin(keep)].reset_index()
    res = {}
    for cell in ("A-H", "A-B", "A-L1", "A-L2"):
        for k in (1.0, 2.0):
            g = T[(T.cell == cell) & (T.k == k) & (T.split == "validation")].copy()
            d = {"mc": lib.monte_carlo(g)}
            for risk in (0.25, 1.0):
                d[f"demo_{risk}"] = lib.demo(g, risk)
                d[f"demo_{risk}_shuffled"] = lib.demo(g, risk, seed=7)
            d["without_best3_coins"] = lib.without_best(g, "sym", 3)
            d["without_best10_days"] = lib.without_best(g.assign(entry_time=g.day), "day", 10)
            res[f"{cell}|{k:g}x"] = d
    (HERE / "out" / "partA_mc_demo.json").write_text(json.dumps(res, indent=1))
    for key, d in res.items():
        print(key, "MC mean", d["mc"]["mean_R"], "dd1%", d["mc"]["maxdd_pct_1"], "P-5", d["mc"]["p_minus5_before_plus5"],
              "| demo .25", d["demo_0.25"]["final_pct"], d["demo_0.25"]["max_dd_pct"], "| 1%", d["demo_1.0"]["final_pct"],
              d["demo_1.0"]["max_dd_pct"], d["demo_1.0"]["taken"], "| -b3c", d["without_best3_coins"], "-b10d", d["without_best10_days"])


if __name__ == "__main__":
    main()
