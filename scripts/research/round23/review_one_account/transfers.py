"""How much money the monthly top-up really moves, and which way. 1 out = exchange to broker."""
import numpy as np, pandas as pd
from tested import *
for acc, (cap, fc, o) in ACC.items():
    x, L = sim(R1, acc, o); lvl = (1 + x).cumprod(); C = L.E + L.B; first = [d for d in L.index if d.day == 1 and d.dayofyear > 1]
    p = [d - pd.Timedelta(days=1) for d in first]; t = (C[p] * (1 - o) - L.E[p]) / lvl[p]                     # + = to the exchanges, share of the account
    print(acc, "top-ups", len(t), "to exchange", int((t > 0).sum()), "to broker", int((t < 0).sum()), "size % of account median", round(100 * t.abs().median(), 2), "max", round(100 * t.abs().max(), 2), "sum a year", round(100 * t.abs().sum() / 4.92, 1))
    lab = pd.read_csv(P.parent / f"one_account/returns_{acc}_bills_outside.csv", index_col=0, parse_dates=True).ret; labn = pd.read_csv(P.parent / f"one_account/returns_{acc}_now.csv", index_col=0, parse_dates=True).ret
    n, _ = sim(R1, acc, 0); print("  lab file", show(lab), "corr with mine", round(np.corrcoef(lab, x)[0, 1], 5)); print("  daily gain lab vs mine: a year", round(36500 * (lab - labn).mean(), 3), round(36500 * (x - n).mean(), 3)); print("  gain without 2025, a year", round(36500 * (x - n)[x.index.year != 2025].mean(), 2))
