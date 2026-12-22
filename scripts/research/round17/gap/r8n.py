"""R8 last tuning round, odd quarters choose: entry funding, exit funding, slots, gap at entry, longest hold. Crash exit at 1.5% on closed minutes."""
import numpy as np
import pandas as pd
import engine as E
from common import H
from r8m import P, a, b, f3, f7, g, liq, mexit

mx = mexit(.015)
V = [("base", -1, -1, 50, -.002, 60), ("f7>0, out f3<-0.1%", 0, -.001, 50, -.002, 60), ("f7>0, out f3<-0.05%", 0, -.0005, 50, -.002, 60), ("+hold 120d", 0, -.001, 50, -.002, 120), ("+100 slots", 0, -.001, 100, -.002, 120),
     ("+gap>=0 at entry", 0, -.001, 50, 0.0, 120), ("f7>0.03%, out f3<-0.05%", .0003, -.0005, 50, -.002, 120), ("f7>0.03%, gap>=0", .0003, -.0005, 50, 0.0, 120), ("30 slots", 0, -.001, 30, -.002, 120)]
rows = []
for nm, F, L, slots, g0, md in V:
    en = liq & (g > g0) & (g < .002) & (f7 > F) & (f3 > max(F, L) if F > -1 else True)
    lv = f3 < L if L > -1 else np.zeros_like(liq)
    h, tr = E.run(P, en, lv, f7, a, b, slots=slots, maxh=24 * md, mx=mx, cap=2.0)
    for q, o in (("odd", True), ("even", False)):
        rows.append(dict(rule=nm, q=q, **E.stats(h, tr, odd=o)))
    rows[-1].update({str(y)[2:]: z.sum() * 100 for y, z in h.ret.groupby(h.index.year)}, pairs=h.n.mean())
t = pd.DataFrame(rows).round(1)
t.to_csv(H / "r8n.csv", index=False)
print(t[["rule", "q", "n", "green", "weeks", "worst", "win", "need", "net", "yr", "dd", "20", "21", "22", "23", "pairs"]].to_string(index=False))
