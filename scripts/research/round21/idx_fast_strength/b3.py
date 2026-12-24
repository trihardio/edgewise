"""When in the day should the same Vote Book orders fill? Decision at the close of t, unless it says 'same-day' (then the signal and the fill share a price: an upper bound)."""
from fills import *
O, C = m("O"), m("C"); VW = d_("VW"); r0 = Q(W0, start="2020-01-02"); chk = F(W0, start="2020-01-02"); print("engine copy differs by at most", np.abs(r0 - chk).max()); up, dn = limits()
line("open / open, 2020-26", r0, None, True)
sh = lambda x: np.vstack([np.full((1, N), np.nan, "float32"), x[:-1]]); shb = lambda x: np.vstack([np.zeros((1, N), bool), x[:-1]])
PC, pup, pdn = sh(np.asarray(C)), shb(up), shb(dn); PX = {"open": (O, None, None), "average": (VW, None, None), "close": (C, up, dn), "same-day close": (PC, pup, pdn)}
for b in PX:
    for s in PX: line(f"buy {b}, sell {s}", F(W0, buy=PX[b][0], sell=PX[s][0], nobuy=PX[b][1], nosell=PX[s][2], start="2020-01-02"))
r1 = Q(W0)["2011":]
for b, s in (("close", "close"), ("same-day close", "open"), ("same-day close", "same-day close")): line(f"2011-26 buy {b}, sell {s}", F(W0, buy=PX[b][0], sell=PX[s][0], nobuy=PX[b][1], nosell=PX[s][2])["2011":], r1, True)
log("b3", 19, "fill moment of the Vote Book orders: open, day average, close, same-day close (upper bound)")
