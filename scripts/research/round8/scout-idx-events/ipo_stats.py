"""Scout round 8: descriptive post-listing stats for IDX stocks whose first Yahoo bar is 2018-01-01 or later (design window only).

NOT a strategy backtest: unconditional "buy at the open after session k, sell at the close k+h" over every listing, no costs, no stop.
Prices are the repo's cached adjusted bars (survivors only: the cache has 1 stopped symbol among 841). Control = equal-weight mean
return of all cached stocks over the same calendar dates. Variants: entry k = 5, 20, 60 (3) x horizon h = 60, 120, 250 (3) = 9.
Also: how many listings start with ARA-like closes (>= +19% day over day) and Yahoo's open==close quirk in the first year.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from div_stats import OUT, load_all


def main() -> None:
    O, C = load_all()
    dates = C.index
    L = pd.read_csv(OUT / "yahoo_first_bar_listings_2018plus.csv", parse_dates=["first", "last"])
    L = L[L["first"] >= pd.Timestamp("2018-01-01")]
    print("listings >=2018 in cache:", len(L))
    # leading ARA-like streak and open==close share
    streaks, oc_same, nbar = [], 0, 0
    for s in L.sym:
        c = C[s].dropna()
        r = c.pct_change()
        n = 0
        for v in r.iloc[1:]:
            if v >= 0.19:
                n += 1
            else:
                break
        streaks.append(n)
        o = O[s].dropna().iloc[:250]
        oc_same += int((o.values == c.reindex(o.index).values[: len(o)]).sum())
        nbar += len(o)
    st = pd.Series(streaks)
    print("leading ARA-like closes after day 1 (>=+19%% per day): share with >=1: %.0f%%, >=3: %.0f%%, >=5: %.0f%%" % (
        (st >= 1).mean() * 100, (st >= 3).mean() * 100, (st >= 5).mean() * 100))
    print("open==close share of first-250 bars: %.1f%%" % (oc_same / nbar * 100))
    print("listings per year with >=3 leading ARA-like closes:", L.assign(a=st.values).query("a>=3").groupby(L['first'].dt.year).size().to_dict())
    rows = []
    for _, r in L.iterrows():
        s = r["sym"]
        c = C[s].dropna()
        i_first = dates.get_loc(r["first"])
        for k in (5, 20, 60):
            for h in (60, 120, 250):
                i0, i1 = i_first + k, i_first + k + h
                if i1 >= len(dates):
                    continue
                e, x = O[s].iloc[i0 + 1], C[s].iloc[i1]
                if not (e > 0 and x > 0):
                    continue
                m = ((C.iloc[i1] / O.iloc[i0 + 1]) - 1).replace([np.inf, -np.inf], np.nan).drop(labels=[s], errors="ignore").mean()
                rows.append({"sym": s, "yr": r["first"].year, "k": k, "h": h, "ret": x / e - 1, "excess": x / e - 1 - m})
    R = pd.DataFrame(rows)
    R.to_csv(OUT / "ipo_post_listing_events_2018plus.csv", index=False)
    for k in (5, 20, 60):
        for h in (60, 120, 250):
            x = R[(R.k == k) & (R.h == h)]
            print(f"k={k:2d} h={h:3d} n={len(x):3d} | ret mean {x.ret.mean()*100:6.1f}% median {x.ret.median()*100:6.1f}% "
                  f">=+10%: {(x.ret >= .10).mean()*100:3.0f}% <=-20%: {(x.ret <= -.20).mean()*100:3.0f}% | excess mean {x.excess.mean()*100:6.1f}% median {x.excess.median()*100:6.1f}%")
    x = R[(R.k == 20) & (R.h == 120)]
    print("k=20 h=120 by listing year (n, median ret %, share>=+10%):",
          {int(y): (len(g), round(g.ret.median() * 100, 1), round((g.ret >= .10).mean() * 100)) for y, g in x.groupby("yr")})


if __name__ == "__main__":
    main()
