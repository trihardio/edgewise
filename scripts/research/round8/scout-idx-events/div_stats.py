"""Scout round 8: descriptive dividend-event stats from the Yahoo dividend table (div_split_universe.py) and the cached IDX bars.

NOT a strategy backtest: no costs, no stop, the cum date is taken as known (an upper bound for a rule that must predict it).
Only data from 2018-01-01 is read (entry dates before that are the holdout). Variants run: run-up windows k = 5, 10, 20 sessions
(3), and one dividend-capture window (open k+1 -> ex-date open, plus the cash dividend, before the 10% dividend tax) for k = 10.
Control = equal-weight mean return of all cached stocks over the same dates (so market drift in Apr-Jun is removed).
"""
from __future__ import annotations

import re
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
OUT = ROOT / "data/results/research/round8/scout-idx-events"
CUT = pd.Timestamp("2018-01-01")


def load_all() -> tuple[pd.DataFrame, pd.DataFrame]:
    op, cl = {}, {}
    for sym in sorted({re.match(r"IDX-(.+?)_1d_", p.name).group(1) for p in (ROOT / "data/cache").glob("IDX-*_1d_*.csv")}):
        best = None
        for p in (ROOT / "data/cache").glob(f"IDX-{sym}_1d_*.csv"):
            df = pd.read_csv(p)
            if best is None or len(df) > len(best):
                best = df
        t = pd.to_datetime(best["time"], utc=True).dt.tz_localize(None).dt.normalize()
        best.index = t
        best = best[best.index >= pd.Timestamp("2017-11-01")]  # lookback only; no event entry before CUT is used
        op[sym], cl[sym] = best["open"], best["close"]
    return pd.DataFrame(op).sort_index(), pd.DataFrame(cl).sort_index()


def main() -> None:
    O, C = load_all()
    dates = C.index
    div = pd.read_csv(OUT / "yf_div_events_2018plus.csv", parse_dates=["ex", "cum"])
    div["yld"] = div["div"] / div["cum_close"]
    div["drop"] = (div["cum_close"] - div["ex_close"]) / div["div"]
    print("dividend events >=2018:", len(div), "| symbols with >=1:", div["sym"].nunique())
    print("per year:", div.groupby(div.ex.dt.year).size().to_dict())
    print("ex-month share %:", (div.groupby(div.ex.dt.month).size() / len(div) * 100).round(0).astype(int).to_dict())
    print("yield per event: median %.2f%%, share >=3%%: %.0f%%, share >=5%%: %.0f%%" % (
        div.yld.median() * 100, (div.yld >= .03).mean() * 100, (div.yld >= .05).mean() * 100))
    print("ex-date raw close fell on ex-date: %.0f%% of events" % ((div.ex_close < div.cum_close).mean() * 100))
    big = div[div.yld >= 0.02]
    print("drop ratio (price fall / dividend), events with yield>=2%%: n=%d median=%.2f mean-trimmed=%.2f" % (
        len(big), big["drop"].median(), big["drop"].clip(-2, 3).mean()))
    # artifact flags: yield above 25% (spin-offs / special distributions)
    print("yield >25%% events (probable corporate-action artefacts): %d" % (div.yld > 0.25).sum())
    d = div[(div.yld <= 0.25) & (div.yld >= 0.01)].copy()  # at least 1% so the cash itself matters; artefacts out
    mkt = C.pct_change(fill_method=None)
    rows = []
    for _, r in d.iterrows():
        s = r["sym"]
        if s not in C.columns or r["cum"] not in dates or r["ex"] not in dates:
            continue
        ic, ie = dates.get_loc(r["cum"]), dates.get_loc(r["ex"])
        for k in (5, 10, 20):
            i0 = ic - k
            if i0 < 0 or dates[i0 + 1] < CUT:
                continue
            e = O[s].iloc[i0 + 1]
            x = C[s].iloc[ic]
            if not (e > 0 and x > 0):
                continue
            stock = x / e - 1
            m = ((C.iloc[ic] / O.iloc[i0 + 1]) - 1).replace([np.inf, -np.inf], np.nan)
            ctrl = m.drop(labels=[s], errors="ignore").mean()
            rec = {"sym": s, "k": k, "yr": r["ex"].year, "runup": stock, "excess": stock - ctrl, "yld": r["yld"]}
            if k == 10:
                ex_open = O[s].iloc[ie]
                cap = ex_open / e - 1 + r["div"] / r["cum_close"]  # adjusted prices already include the dividend: undo below
                rec["capture_raw"] = (r["ex_close"] / r["cum_close"]) - 1 + r["yld"]  # drop plus cash, ex-date close basis
            rows.append(rec)
    R = pd.DataFrame(rows)
    R.to_csv(OUT / "div_runup_events_2018plus.csv", index=False)
    for k in (5, 10, 20):
        x = R[R.k == k]
        print(f"k={k:2d} n={len(x):4d} syms={x.sym.nunique():3d} | run-up mean {x.runup.mean()*100:5.2f}% median {x.runup.median()*100:5.2f}% "
              f"| excess vs mkt mean {x.excess.mean()*100:5.2f}% median {x.excess.median()*100:5.2f}% | share excess>1.2%: {(x.excess > .012).mean()*100:.0f}%")
    x = R[R.k == 10]
    print("k=10 by year (n, mean excess %):", {int(y): (len(g), round(g.excess.mean() * 100, 2)) for y, g in x.groupby("yr")})
    print("k=10 by yield band (n, mean excess %):", {b: (len(g), round(g.excess.mean() * 100, 2)) for b, g in
                                                     x.groupby(pd.cut(x.yld, [0.01, 0.02, 0.04, 0.08, 0.25]), observed=True)})
    print("ex-date day return incl. cash (cum close -> ex close + yield), median %.2f%%, mean %.2f%%" % (
        x.capture_raw.median() * 100, x.capture_raw.mean() * 100))
    print("distinct cum dates in k=10 set:", R[R.k == 10].shape[0], "events; clustering: events per cum month ->",
          R[R.k == 10].groupby(R[R.k == 10].yr).size().to_dict())


if __name__ == "__main__":
    main()
