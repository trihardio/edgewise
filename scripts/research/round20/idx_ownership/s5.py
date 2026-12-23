"""Map 3: KSEI holder types. Level and 1, 3, 6, 12-month change of each type's share of the company, rank against later returns."""
import sys, numpy as np, pandas as pd, panel, lib, ksig, panel_long
W = ksig.frac(); era = sys.argv[1]
m = panel.load(["O","C","close","traded","lock_up","val20"]) if era == "new" else panel_long.load(); days = m["C"].index; cut = "2023-07" if era == "new" else "2017-07"; hi = None if era == "new" else "2020-01-01"; out = []
for k in ksig.G:
    w = W[k]
    for n in (0, 1, 3, 6, 12):
        s = w if n == 0 else w - w.shift(n); s = ksig.at(s, days); out.append(lib.smap(m, s, f"{k}.{n or 'lvl'}", ks=(20, 60), minval=5e9 if era == "new" else 2e9, gap=21, pr=False, cut=cut, hi=hi))
d = pd.concat(out); d.to_csv(panel.D / f"s5_{era}.csv", index=False); print(era, "months", d.days.max()); g = d[d.k == 60].copy(); g["score"] = g.t_ic.abs(); print(g.sort_values("score", ascending=False)[["sig","n","ic","t_ic","q1","q3","q5","t_top","t_bot","top_a","top_b"]].head(34).round(1).to_string(index=False))
