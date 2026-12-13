"""Round 14.5 C, task 4: V36 trades (round 14, engine M, 1x costs, design+validation, fin_trades_V36.csv) summed over the
bear windows of the shared label. Crypto windows = round 14 fin_episodes.csv rows; IDX windows = episodes.csv (idx, bear).
A calendar slice of an existing trade list: no search. Writes out/episodes_v36.csv."""

from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
R14 = HERE.parents[1] / "round14"
f = pd.read_csv(R14 / "w3_options" / "out" / "fin_trades_V36.csv", parse_dates=["entry"])
f["day"] = f.entry.dt.tz_localize(None).dt.normalize()
ep = pd.read_csv(R14 / "episodes.csv", parse_dates=["first", "last"])
rows = []
for mk in ("crypto", "idx"):
    for e in ep[(ep.market == mk) & (ep.regime == "bear") & (ep["last"] >= "2021-04-01")].itertuples():
        g = f[(f.day >= e.first) & (f.day <= e.last)]
        rows.append({"label_market": mk, "first": e.first.date(), "last": e.last.date(), "mkt_change_pct": e.change_pct,
                     "trades": len(g), "meanR": round(g.R.mean(), 3) if len(g) else None, "sumR": round(g.R.sum(), 2),
                     "pct_equity_at_0.25pct": round(g.R.sum() * 0.25, 2), "pct_equity_at_1pct": round(g.R.sum(), 2),
                     "losing_trades": int((g.R <= 0).sum()), "worst": round(g.R.min(), 3) if len(g) else None})
r = pd.DataFrame(rows)
r.to_csv(HERE / "out" / "episodes_v36.csv", index=False)
print(r.to_string(index=False))
