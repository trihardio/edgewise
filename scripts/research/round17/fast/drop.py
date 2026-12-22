"""Follow-up to map15.py C, design years only (2021-2023): buy a sharp 15m drop, no memecoins, sell after 1 or 2 hours.
Kill rule, written before the run: dead unless the net at 1x cost is positive in all three years AND positive at 2x
cost over the whole design, for at least one of the 8 cells (3, 4, 5, 6 sigma x 1h, 2h)."""
import contextlib
import io
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
with contextlib.redirect_stdout(io.StringIO()):
    from map15 import U, Y, cost, idx, lib, r, sd, syms

cls = np.array([lib.coin_class(s) for s in syms])
ok = U & (cls != "meme")[None, :] & (cls != "memecoin")[None, :]
print("classes", dict(zip(*np.unique(cls, return_counts=True))), "cost used", sorted({round(float(c) * 100, 2) for c in cost[ok.any(0)]}))
z = (r / sd).to_numpy()
print("cell | trades/yr | gross | net 1x | net 2x | win (break-even) | net by year 2021 2022 2023 | day-mean t of net | no best 10 days | worst day mean")
n_pass = 0
for s in (3, 4, 5, 6):
    for h, nm in ((4, "1h"), (8, "2h")):
        i, j = np.nonzero((z < -s) & ok & np.isfinite(Y[h]))
        g, c = Y[h][i, j].astype(float), cost[j].astype(float)
        x, d = g - c, idx[i]
        day = pd.Series(x).groupby(d.floor("D")).mean()
        yr = pd.Series(x).groupby(d.year).mean() * 100
        w, l_ = x[x > 0].mean(), -x[x <= 0].mean()
        top = pd.Series(x).groupby(d.floor("D")).sum().nlargest(10).index
        rest = x[~d.floor("D").isin(top)].mean() * 100
        good = (yr > 0).all() and (g - 2 * c).mean() > 0
        n_pass += good
        print(f"{s}s {nm} | {len(x)/3:6.0f} | {g.mean()*100:+.2f} | {x.mean()*100:+.2f} | {(g-2*c).mean()*100:+.2f} | {(x>0).mean()*100:.0f}% ({100*l_/(w+l_):.0f}%) | "
              f"{' '.join(f'{v:+.2f}' for v in yr)} | {day.mean()/day.std()*len(day)**.5:+.1f} | {rest:+.2f} | {day.min()*100:+.1f} {'PASS' if good else ''}")
print("cells that clear the kill rule:", n_pass, "of 8")
