"""December 1-21, 2026: are the facts on the same scale as November, and which coins and days made the result?"""
from acct import *
c = Chunk(2026, dec=True); d0 = int(c.idx.searchsorted(DEC0)); n0 = d0 - 720; print("coins trading Nov/Dec per hour", c.u[:, n0:d0].sum(0).mean(), c.u[:, d0:].sum(0).mean())
for k, nm in enumerate(c.names):
    a, b = c.X[k][:, n0:d0][c.u[:, n0:d0]], c.X[k][:, d0:][c.u[:, d0:]]; sa, sb = np.nanstd(a), np.nanstd(b); ma, mb = np.isnan(a).mean(), np.isnan(b).mean()
    if not .6 < sb / sa < 1.7 or mb - ma > .05 or abs(np.nanmedian(a) - np.nanmedian(b)) > sa: print("changed:", nm, "swing", f"{sa:.4g} {sb:.4g}", "median", f"{np.nanmedian(a):.4g} {np.nanmedian(b):.4g}", "missing", round(ma, 2), round(mb, 2))
W = target(c, [f"m_all_{s}_0_0" for s in (1, 2, 5, 6)], .2, 0); x, _ = sim(c, W, .006, 1, 1); print("by day", (x["2026-12-01":] * 100).round(1).tolist())
p = (W[d0 - 1:c.T - 1].T * c.net[:, d0:]); s = pd.Series(p.sum(1) * 100, c.cols).sort_values(); print("worst coins %", s.head(6).round(2).to_dict(), "best", s.tail(6).round(2).to_dict()); l = np.where(W[d0 - 1:c.T - 1].T > 0, p, 0).sum() * 100; print("long side", round(l, 1), "short side", round(p.sum() * 100 - l, 1))
