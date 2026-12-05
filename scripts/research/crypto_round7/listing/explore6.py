"""Descriptive (TRAINING entries only): decay from age e by listing year and by BTC regime at the listing."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, pandas as pd
import lib, panel
P = panel.load_panel()
TR = pd.Timestamp("2022-07-01", tz="UTC") - pd.Timedelta("30D")
rows = []
for (s, k), g in P.groupby(["sym", "seg"]):
    t = g.index
    for e in (1, 3, 7):
        h = 30
        if e + h < len(g) and t[e] < TR:
            rows.append((s, e, np.log(g.o.iloc[e + h] / g.o.iloc[e]), t[0].year, g.b_up200.iloc[e], g.perp_first.iloc[0] == g.perp_first.iloc[0]))
D = pd.DataFrame(rows, columns=["sym", "e", "r30", "ly", "bull", "perp"])
print("log return of 30 days from the open of age e (all spot listings, training):")
print(D.pivot_table(index="ly", columns="e", values="r30", aggfunc=["mean", "count"]).round(3).to_string())
print(D.assign(bull=D.bull.map({1.0: "BTC>200d", 0.0: "BTC<=200d"})).pivot_table(index="bull", columns="e", values="r30", aggfunc=["mean", "count"]).round(3).to_string())
