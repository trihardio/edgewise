"""Frozen part ten: the state echo read once on December. state4.py"""
import sys; sys.argv = [sys.argv[0], "ALL"]
from state2 import *
two = q.copy(); l1 = C.shift(1).stack().rename("l1").rename_axis(["d", "st"]).reset_index(); two = two.merge(l1, on=["d", "st"]); two["same"] = (two.b == np.array(BK)[np.clip(np.searchsorted(E_[1:-1], two.l1), 0, 4)]) * 1.; two = two[(two.bid > 0) & (two.ask < 1)].copy(); two["lm"] = lg(two.mid); two["u"] = two.same * 4 * two.mid * (1 - two.mid); two["X"] = np.nan; two["day"] = two.d
dec = sorted(two.d[two.d > CUT].unique()); print("event days", len(dec), dec[0].date(), dec[-1].date(), "events", two[two.d > CUT].e.nunique())
for hs in ((1, 4), (5, 15)):
    z = two[two.k.between(*hs)]
    for d in dec: tr = z[z.d < d]; te = z.index[z.d == d]; v = logit.fit(tr[["lm", "u"]], tr.yes, 5.); two.loc[te, "X"] = logit.prob(v, z.loc[te, ["lm", "u"]])
    y = two[two.k.between(*hs) & (two.d > CUT)]; print(f"hours {hs} last weights", np.round(v, 2), "log loss middle", loss(y.mid, y.yes).mean().round(4), "with echo", loss(y.X, y.yes).mean().round(4), "| miss of yesterday's bucket", (100 * (y.yes - y.mid)[y.same == 1]).mean().round(1), "c, others", (100 * (y.yes - y.mid)[y.same == 0]).mean().round(1))
    for ed in (.03, .06): b = bets(y, ed); line(f"   edge {ed}", b, "side"); line("      an hour later", bets(y, ed, late=True)); line("      2c worse", bets(y, ed, slip=.02))
    a = y[y.same == 1].sort_values("ts").drop_duplicates("t").copy(); a["cost"] = 1 - a.bid + fee(a.bid); a["pl"] = 1 - a.yes - a.cost; line("   NO on yesterday's bucket, first quote", a, "b")
