"""One read of the frozen NO rule on the second sample (days 4-5 of every 8), without any event seen in the first."""
import numpy as np, pandas as pd
import pm_roll as R
old = set(pd.read_parquet("data/pm_all_weekly.parquet", columns=["ev"]).ev); r = pd.read_parquet("data/pm_all4_no.parquet"); n0 = r.ev.nunique(); r = r[~r.ev.isin(old)]; print("events", n0, "new", r.ev.nunique())
r = r[(r.k7 >= 3) & (r.name0 == "Yes")]; r["base"] = (1 - r.no_px).fillna(1 - r["last"] + .03); r["tin"] = r.no_t.fillna(r.ts + 3 * 86400); R.r = r
z = R.cell("5-50", "any", "all", 200)
for x in (0., .01, .02):
    q = R.roi(z, x); g = q.groupby(z.ev).mean(); y = q.groupby([z.y, z.ev]).mean().groupby(level=0).mean(); print(f"+{x * 100:.0f}c: markets {len(z)} events {len(g)} paid {z.base.mean() + x:.3f} NO won {1 - z.win.mean():.3f} | a bet {g.mean() * 100:.2f}% t {g.mean() / g.std() * len(g) ** .5:.2f} |", " ".join(f"{a}:{b * 100:.1f}" for a, b in y.items()))
for x in (0., .01, .02): s, u = R.account(z, x, .025, t0="2024-01-01"); R.rep(s, f"account +{x * 100:.0f}c", u)
for b in ("5-10", "10-20", "20-35", "35-50"):
    q = R.cell(b, "any", "all", 200); g = R.roi(q).groupby(q.ev).mean(); print(b, len(g), f"{g.mean() * 100:.2f}% t {g.mean() / g.std() * len(g) ** .5:.2f}", end=" | ")
