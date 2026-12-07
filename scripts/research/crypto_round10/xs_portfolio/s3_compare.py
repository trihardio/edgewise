"""Round 9 residual momentum S3 next to the round 10 baskets (design only, nothing re-tuned).

Re-runs round 9's frozen S3 code in memory (s2_resid with SIGN = -1, as s3_mirror.py does) to get its daily P&L,
sums it per rebalance week (Monday t .. Sunday t+6 rows, i.e. Monday open to Monday open), and correlates it with
the weekly net returns of every round 10 version in weekly_design.csv. Writes s3_compare.json only.

  .venv/bin/python -I scripts/research/crypto_round10/xs_portfolio/s3_compare.py
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import xs  # noqa: E402

sys.path.insert(0, str(xs.R9DIR))
import lib as r9lib  # noqa: E402
import s2_resid  # noqa: E402

s2_resid.SIGN, s2_resid.NAME = -1, "s3"
P = r9lib.Panel(r9lib.CUT, "design")
trades, _ = s2_resid.simulate(P)
T, daily = s2_resid.price(P, trades, 1.0)
assert P.days.max() < xs.CUT
s3_total = float(daily.sum() * 100)
wk = pd.read_csv(xs.OUT / "weekly_design.csv", index_col=0, parse_dates=True)
mon = [P.days.get_loc(t) for t in wk.index]
edges = mon + [P.N]
s3w = np.array([daily[a:b].sum() for a, b in zip(edges[:-1], edges[1:])])
corr = {c.split("|")[0]: round(float(np.corrcoef(wk[c].to_numpy(), s3w)[0, 1]), 3)
        for c in wk.columns if c.endswith("|1x") and c.count("|") == 1}
d = json.loads((xs.r9.OUT / "s3_design.json").read_text())
a = d["1x"]
need_mean = a["mean_net_bps"] / a["sharpe"]            # Sharpe 1.0 at the same daily volatility and trade count
out = {"s3_rerun": {"trades": int(len(T)), "mean_net_bps": float((T["net"] / T["g"]).mean() * 1e4),
                    "daily_sum_pct": s3_total, "weekly_sharpe": round(xs.sharpe_w(s3w), 3)},
       "s3_file": {k: a[k] for k in ("trades", "mean_net_bps", "mean_gross_bps", "mean_cost_bps", "mean_fund_bps",
                                     "sharpe", "max_dd_pct", "t_by_day")},
       "s3_2x": {k: d["2x"][k] for k in ("mean_net_bps", "mean_fund_bps", "sharpe")},
       "to_pass_sharpe_1": {"mean_net_bps_needed": need_mean, "extra_bps_per_trade": need_mean - a["mean_net_bps"],
                            "or_daily_vol_cut_pct": (1 - a["sharpe"] / 1.0) * 100,
                            "cost_bps_if_gross_unchanged": a["mean_cost_bps"] - (need_mean - a["mean_net_bps"])},
       "corr_weekly_with_s3": corr}
xs.dump(out, "s3_compare.json")
print(json.dumps(out)[:2500])
