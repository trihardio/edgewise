"""New Three (IDX picks): the mean of 15 accounts of 20 slots, refilled every night, against the same 15 accounts evened out only each January, when the choice changes
(the reviewer already charges the switch). Every inner account counts whole shares, lots and one tick a side."""
import itertools

from common import *

import sys

sys.dont_write_bytecode = True
P = np.load(R22 / "review_picks_idx/data/fixed_grid.npy")
z = np.load(R22 / "picks_idx/data/persist.npz")
dd, inv0, f = pd.DatetimeIndex(z["days"]), z["inv"], read(R22 / "review_picks_idx/returns_new_three_account_corrected.csv")
y = dd.year.to_numpy()
print("versions, days", P.shape, len(dd))
old, new, month, picks, last = np.zeros(len(dd)), np.zeros(len(dd)), np.zeros(len(dd)), {}, set()
for Y in range(2016, 2027):
    s = P[:, y < Y]
    b = np.argsort(-(s.mean(1) / s.std(1)))[:15]
    q = np.flatnonzero(y == Y)
    X = pd.DataFrame(P[b][:, q].T.astype(float), dd[q])
    fee = len(set(b) - last) / 15 * inv0[b].mean() * .016 * (1 if last else .5)      # as in the review; its repaired run uses the repaired accounts' own invested share
    old[q], new[q], month[q] = X.mean(axis=1), pots(X), pots(X, "M")
    for o in (old, new, month):
        o[q[0]] -= fee
    last = set(b)
on = y >= 2016
s = lambda v: pd.Series(v, dd)[on]
print("gap to the reviewer's file, largest day", float((s(old) - f).abs().max()), "correlation", round(float(s(old).corr(f)), 6))
show("mean of pots (delivered)", f)
show("pots refilled monthly", s(month))
show("pots evened out each January only", s(new))
save("new_three", s(new))
