"""Is the night's long leg more than the usual night drift of volatile names? Against the average of its own ATR tenth, by year; and what it buys."""
import numpy as np, pandas as pd
import night2 as N
from book2 import D, sr, line
o = N.o.reset_index(drop=True); o = o[o.adv >= 5e7].reset_index(drop=True); o["ab"] = (o.groupby("d").atr.rank(pct=True) * 10).clip(upper=9.99).astype(int); o["cm"] = o.groupby(["d", "ab"]).xg.transform("mean")
P = pd.read_parquet(D / "panel.parquet", columns=["sym", "d", "on60", "io60", "pret", "pday", "clv", "prv", "hh"], filters=[("adv", ">=", 5e7)])
for nm, u in (("ndx", o[o.nq]), ("all", o), ("all $300m", o[o.adv >= 3e8])):
    s, l = N.legs(u, "gn", 5); print("\n==", nm); z = l.groupby("d").xg.mean() - .001; line(z, "long vs SPY net"); c = l.groupby("d").cm.mean() - .001; line(c, "same ATR tenth, net"); line((l.xg - l.cm).groupby(l.d).mean() - .001, "long minus its tenth, net 1 leg"); line((l.xg - l.cm).groupby(l.d).mean()[lambda x: x.index.year != 2020] - .001, "  without 2020"); line((-(s.xg - s.cm)).groupby(s.d).mean() - .001, "short minus its tenth")
l = l.merge(P, on=["sym", "d"]); a = o.merge(P, on=["sym", "d"]); print(pd.DataFrame({"long": l[["on60", "io60", "pret_y", "pday", "clv", "prv_y", "hh", "atr"]].median(), "all": a[["on60", "io60", "pret_y", "pday", "clv", "prv_y", "hh", "atr"]].median()}).round(4).T.to_string())
