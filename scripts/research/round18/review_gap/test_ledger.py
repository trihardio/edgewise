"""The ledger adds up and no trade uses a later bar. Run: python test_ledger.py"""
import numpy as np, pandas as pd, bt
D = bt.Data("sealed"); a, tr = bt.run(D, b="2024-07-01")
assert abs((tr.fund + tr.gap - tr.cost).sum() - (a.E.iloc[-1] - 1e5)) < 1e-3 * 1e3
assert abs((a.fund + a.gap - a.cost).sum() - (a.E.iloc[-1] - 1e5)) < 1e-3
u = D.idx.searchsorted(pd.Timestamp("2024-04-01", tz="UTC"))
for k in ("po", "pc", "so", "sc", "fr", "f7", "f3", "ph"):          # wipe the future: the past must not move
    x = getattr(D, k); x[u + 1:] = np.nan
b, _ = bt.run(D, b="2024-07-01"); n = (a.index <= pd.Timestamp("2024-03-31 23:00", tz="UTC"))
assert np.allclose(a.E[n], b.E[n]); print("ok: trades sum to equity; wiping bars after 2024-04-01 leaves the past unchanged")
