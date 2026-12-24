"""Hit rate and average of single names in the night book as claimed (3 a side, all US, $50m+), after costs and the auction loss, 2015-26; and the last 12 months of both books."""
import numpy as np, pandas as pd
import night2 as N
from book2 import D, sr
o = N.o[(N.o.adv >= 5e7) & (N.o.d >= pd.Timestamp(2015, 1, 1))].reset_index(drop=True); s, l = N.legs(o, "gn", 3)
for nm, x in (("long", l.xg - .0086 * l.atr - .001), ("short", -s.xg - .0009 * s.atr - .0011), ("both", pd.concat([l.xg - .0086 * l.atr - .001, -s.xg - .0009 * s.atr - .0011]))): print(nm, len(x), "win", round((x > 0).mean(), 3), "avg bps", round(x.mean() * 1e4, 1), "avg win", round(x[x > 0].mean(), 4), "avg loss", round(x[x < 0].mean(), 4), "worst", round(x.min(), 2))
for f in ("opening_auction_pairs", "overnight_auction_pairs", "day_and_night"): r = pd.read_csv(D.parent / f"returns_{f}.csv", parse_dates=["date"]).set_index("date").ret; print(f, len(r), "last 12 months", round((1 + r.iloc[-252:]).prod() - 1, 3), "last 3 months", round((1 + r.iloc[-63:]).prod() - 1, 3))
