"""Two last checks on the Quarter Opener: the evening list a trader would really have (KSEI file and prices as of that evening, rebuilt from cut data), and what the first session's open costs when it gaps."""
import numpy as np, pandas as pd, lib, panel, ksig
from final_quarter import era, W
m, mv, gate, S = era(False); s = S["forbank+mom"]; days = s.index; q = pd.Series(days.to_period("Q"), days); k0 = np.flatnonzero((q != q.shift(-1)).values)[:-1]; k0 = k0[days[k0] >= "2020-12-29"]; bad = 0
for i in k0[::5]:                                       # cut everything after that evening and rank again
    C = m["C"].iloc[:i + 1].ffill(limit=5); u = (m["val20"].iloc[i] >= mv) & m["traded"].iloc[i]; r = lambda x: x.where(u).rank(pct=True); w = {p: W["FIB"].loc[p] for p in W["FIB"].index if (p + 1).start_time <= days[i] - pd.Timedelta(days=0) and p < days[i].to_period("M")}; f = W["FIB"].loc[max(p for p in w if W["FIB"].loc[p].notna().any())].reindex(C.columns)
    z = r(f) + sum(r(C.iloc[-1] / C.iloc[-1 - k] - 1) for k in (60, 120, 240)) / 3; a, b = list(z.nlargest(10).index), list(s.iloc[i].nlargest(10).index); bad += a != b; print(days[i].date(), "same list" if a == b else ("DIFFERENT", a, b))
O, C = m["O"], m["C"]; g = []
for i in k0:
    if i + 16 >= len(days): continue
    t = list(s.iloc[i].nlargest(10).index); g.append((days[i + 1].date(), (O.iloc[i + 1][t] / C.iloc[i][t] - 1).mean() * 100, (C.iloc[i + 1][t] / O.iloc[i + 1][t] - 1).mean() * 100, (O.iloc[i + 16][t] / C.iloc[i + 1][t] - 1).mean() * 100, int(m["lock_up"].iloc[i + 1][t].sum())))
g = pd.DataFrame(g, columns=["day", "gap", "first_day", "rest", "locked"]); print(g[["gap", "first_day", "rest"]].agg(["mean", "median"]).round(2).to_string(), "| t", (g[["gap", "first_day", "rest"]].mean() / g[["gap", "first_day", "rest"]].std() * len(g) ** .5).round(1).to_dict(), "| could not be bought", g.locked.sum())
