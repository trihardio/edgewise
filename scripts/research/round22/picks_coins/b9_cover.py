"""How complete are the open-interest files inside slices that a trader could have known (the top n of the calendar month before), and what do the coins without a file do?"""
import rank
from rank import *

F = np.load(H / "data/fwd.npz")
Z = np.load(H / "data/facts.npz")
yr = days.year.to_numpy()
r = np.where(np.isfinite(F["ret7"]), F["ret7"] - F["fund7"], np.nan).astype(float)
for n in (40, 50, 75, 100, 200):
    U = (rank._rk <= n) & fine
    has = np.isfinite(Z["oi_size"]) & U
    ab = np.abs(r)
    m = lambda x, w: float(np.nanmean(np.where(w, x, np.nan)))
    late = yr >= 2022
    w = late[:, None]
    print(n, "with a file % by year", {y: round(100 * float(has[yr == y].sum() / U[yr == y].sum()), 1) for y in range(2022, 2027)},
          f"| size of the next week's move: with {100 * m(ab, has & w):.1f}% without {100 * m(ab, U & ~has & w):.1f}% | net return with {100 * m(r, has & w):+.2f}% without {100 * m(r, U & ~has & w):+.2f}%")
