"""Fill moment and turnover of the fast vote book, 2020-26. The same-day close is an upper bound (signal and fill share a price)."""
from fills import *; from c2 import targets
V = np.load(D / "V_fast.npy"); W = targets(V); O, C = m("O"), m("C"); VW = d_("VW"); up, dn = limits(); sh = lambda x: np.vstack([np.full((1, N), np.nan, "float32"), x[:-1]]); shb = lambda x: np.vstack([np.zeros((1, N), bool), x[:-1]])
PX = {"open": (O, None, None), "average": (VW, None, None), "close": (C, up, dn), "same-day close": (sh(np.asarray(C)), shb(up), shb(dn))}
for b, s in (("open", "open"), ("open", "average"), ("average", "average"), ("close", "open"), ("close", "close"), ("same-day close", "open"), ("same-day close", "same-day close")): line(f"buy {b}, sell {s}", F(W, buy=PX[b][0], sell=PX[s][0], nobuy=PX[b][1], nosell=PX[s][2], start="2020-01-02"))
for x in (0., .5, 1.): line(f"open, {x} tick a side", F(W, tb=x, ts=x)["2011":])
r, t, i = Q(W, full=True); i = i["2011":]; t = t[t.tin >= at("2011-01-01")]; print(f"invested {i.inv.mean():.2f}, names {i.npos.mean():.1f}, turnover {i.turn.mean() * 243:.1f} a year, trades {len(t)}, win {100 * (t.ret > 0).mean():.0f}%, mean {100 * t.ret.mean():.1f}%, median {100 * t.ret.median():.1f}%, held {(t.tout - t.tin).median():.0f}, entry days {t.tin.nunique()}")
log("c4", 9, "fill moment and tick cost of the fast vote book")
