"""Scout round 8: causal version of the dividend run-up descriptive (div_stats.py had lookahead on the cum date and the yield).

Rule used (descriptive, not a backtest; no costs, no stop): for every symbol with a dividend event E(t-1) in the table, predict the
next cum date as E(t-1).cum + 364 days (rolled forward to a session), enter at the open of session (pred_cum - k + 1), exit at the
close of the predicted cum session. The trade is taken whether or not the company pays that year (not knowable in advance); the
size band is the PRIOR year's yield (known). Control = equal-weight mean of all cached stocks over the same dates.
Entries only from 2019 on (E(t-1) comes from 2018+ data; nothing before 2018 is read). Variants: k = 5, 10, 20 (3) x 4 yield bands.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from div_stats import OUT, load_all

CUT = pd.Timestamp("2018-01-01")


def main() -> None:
    Oo, Cc = load_all()
    dates = Cc.index
    div = pd.read_csv(OUT / "yf_div_events_2018plus.csv", parse_dates=["ex", "cum"])
    div["yld"] = div["div"] / div["cum_close"]
    div = div[(div.yld <= 0.25) & (div.yld > 0)]
    # one event per symbol-year-month is enough: keep the largest dividend of each symbol and calendar year (final dividend)
    div["yr"] = div.cum.dt.year
    final = div.sort_values("div", ascending=False).groupby(["sym", "yr"]).head(1)
    rows = []
    for _, r in final.iterrows():
        s = r["sym"]
        if s not in Cc.columns:
            continue
        pred = r["cum"] + pd.Timedelta(days=364)
        j = dates.searchsorted(pred)
        if j >= len(dates) - 1:
            continue
        for k in (5, 10, 20):
            i0 = j - k
            if i0 < 0 or dates[i0 + 1] < pd.Timestamp("2019-01-01"):
                continue
            e, x = Oo[s].iloc[i0 + 1], Cc[s].iloc[j]
            if not (e > 0 and x > 0):
                continue
            m = ((Cc.iloc[j] / Oo.iloc[i0 + 1]) - 1).replace([np.inf, -np.inf], np.nan)
            ctrl = m.drop(labels=[s], errors="ignore").mean()
            rows.append({"sym": s, "k": k, "yr": dates[j].year, "pred_yld": r["yld"], "ret": x / e - 1, "excess": x / e - 1 - ctrl})
    R = pd.DataFrame(rows)
    R.to_csv(OUT / "div_causal_events_2019plus.csv", index=False)
    for k in (5, 10, 20):
        x = R[R.k == k]
        print(f"k={k:2d} n={len(x)} syms={x.sym.nunique()} excess mean {x.excess.mean()*100:5.2f}% median {x.excess.median()*100:5.2f}% "
              f"share>1.2%: {(x.excess > .012).mean()*100:.0f}% share>0: {(x.excess > 0).mean()*100:.0f}%")
    x = R[R.k == 10]
    print("k=10 by year (n, mean, median excess %):", {int(y): (len(g), round(g.excess.mean() * 100, 2), round(g.excess.median() * 100, 2))
                                                         for y, g in x.groupby("yr")})
    print("k=10 by PRIOR-year yield band (n, mean, median):",
          {str(b): (len(g), round(g.excess.mean() * 100, 2), round(g.excess.median() * 100, 2))
           for b, g in x.groupby(pd.cut(x.pred_yld, [0, 0.02, 0.04, 0.08, 0.25]), observed=True)})


if __name__ == "__main__":
    main()
