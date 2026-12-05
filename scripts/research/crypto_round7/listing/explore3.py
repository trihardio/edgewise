"""Event study restricted to entries where the coin's perp exists (training only). By spot age e_s and by perp age e_p."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, pandas as pd
import lib, panel
P = panel.load_panel()
TR = pd.Timestamp("2022-07-01", tz="UTC") - pd.Timedelta("30D")
P["pday"] = P["perp_first"].dt.floor("D")
rows = []
for (s, k), g in P.groupby(["sym", "seg"]):
    if g["pday"].isna().all():
        continue
    o = g["o"].to_numpy(); t = g.index; pd0 = g["pday"].iloc[0]
    for i in range(1, len(g)):
        if t[i] < pd0 or t[i] >= TR:
            continue
        ep = (t[i] - pd0).days
        for h in (3, 7, 14, 30):
            if i + h < len(g):
                rows.append((s, i, ep, h, np.log(o[i + h] / o[i]), t[i]))
E = pd.DataFrame(rows, columns=["sym", "es", "ep", "h", "r", "t"])
def tab(col, bins):
    E["b"] = pd.cut(E[col], bins, right=False)
    for h in (7, 30):
        x = E[E.h == h].groupby("b", observed=True).agg(n=("r", "size"), coins=("sym", "nunique"), mean=("r", "mean"), med=("r", "median")).round(3)
        print(f"--- by {col}, hold {h}d (log, long-side sign; negative = shorts win) ---"); print(x.T.to_string())
tab("es", [1, 3, 7, 15, 30, 60, 120, 240, 5000])
tab("ep", [0, 1, 3, 7, 15, 30, 60, 120, 240, 5000])
