"""Does the tide book earn in the sessions the Quarter Opener sits in cash? And money-market interest on the idle days."""
import pandas as pd, panel, lib
from final_quarter import f
rd = lambda n: pd.read_csv(panel.H / n, parse_dates=["date"]).set_index("date").ret
q, t = rd("out/chain_day_average.csv")["2022":], rd("returns_foreign_tide_rolling.csv"); t = t.reindex(q.index).fillna(0); d = pd.Series(q.index.to_period("Q"), q.index); n = d.groupby(d).cumcount() + 1
w = n <= 16; print("tide, first 16 sessions", f(t.where(w, 0))); print("tide, the rest", f(t.where(~w, 0))); sw = ((n == 17) & (t != 0)) * .008
c = q.where(w, 0) + t.where(~w, 0) - sw; print("opener 2022-26", f(q)); print("both", f(c)); print("both without 2025", lib.stat(c[c.index.year != 2025])["cagr"]); lib.log("chain", "c1 opener then tide", "rolling returns joined", f(c)[:45])
