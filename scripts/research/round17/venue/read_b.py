"""stats() prints only the count under 10 trades. The same frozen trades of book B in the sealed window, with the same formulas, written out; and A and B side by side by year."""
import final
from rules import *
P = pd.read_pickle(D / "panel_bh_all.pkl")
for b, P in (("A", pd.read_pickle(D / "panel_bb_all.pkl")), ("B", P)):
    va, vb, _, _, S, E = final.BOOKS[b]
    for k in (1.0, 2.0):
        p, n, x = book(trades(P, va, vb, **final.FROZEN, k=k), S, E, *final.SIZE[b])
        on, eq, wk = p[n > 0], p.cumsum(), p.resample("W").sum()[n.resample("W").max() > 0]
        w, yrs = x.net > 0, (E - S).days / 365.25
        aw, al = x.net[w].mean(), -x.net[~w].mean()
        print(b, f"{k:g}x", dict(n=len(x), win=round(w.mean() * 100, 1), need=round(100 * al / (aw + al), 1), net=round(x.net.mean() * 100, 2), yr=round(p.sum() / yrs, 2), green=round((on > 0).mean() * 100, 1), green_all_days=round((p > 0).mean() * 100, 1), weeks=round((wk > 0).mean() * 100, 1), worst=round(p.min(), 2),
              dd=round((eq.cummax() - eq).max(), 2), used=round(n.mean() / final.SIZE[b][0] * 100, 1), days_on=len(on), by_year=p.groupby(p.index.year).sum().round(2).to_dict()))
