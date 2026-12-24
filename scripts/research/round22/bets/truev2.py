"""TruEV with only what was public: the value of the day before counts from 15 UTC on (Kalshi settles it at 14:05). Beside it: known at 13, known at 1."""
from truevlib import *
x = markets(); v = index(x); q = quotes_(x)
for kn in (15, 13, 7, 1):
    j = chance(q, fair(v, known=kn)); two = j[(j.bid > 0) & (j.ask < 1)]; g = two.groupby(pd.cut(two.tau, [0, 4, 8, 12, 14, 18, 22, 24, 29])); print(f"== value of the day before known at {kn} UTC | log loss quote / copper:", " ".join(f"{b.left + 1}-{b.right}: {loss(z.mid, z.yes).mean():.3f}/{loss(z.P, z.yes).mean():.3f}" for b, z in g))
    for a, b in ((1, 12), (13, 18), (15, 22), (1, 23)):
        z = j[j.k.between(a, b)]
        for ed in (.05, .1): line(f"hours {a}-{b} edge {ed}", bets(z, ed, p="P"))
        line("   edge 0.05 an hour later", bets(z, .05, p="P", late=True)); line("   edge 0.05, 3c worse", bets(z, .05, slip=.03, p="P"))
j = chance(q, fair(v)); b = bets(j[j.k.between(1, 23)], .05, p="P"); line("known 15, hours 1-23, edge 5c by month", b.assign(mo=b.d.dt.month), "mo"); line("   by side", b, "side"); line("   by hour", b.assign(h=pd.cut(b.k, [0, 2, 6, 12, 18, 23])), "h")
