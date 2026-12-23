from tw import *
W14, W30 = pairs(14), pairs(30); print({y: tuple(int((W14.d.isin(np.flatnonzero(DYR == y)) & (W14.c >= c)).sum()/365) for c in (.85, .9, .93)) for y in range(2020, 2027)})
for nm, W in (("L14", W14), ("L30", W30)):
    for c in (.85, .9, .93):
        for n in (24, 168, 336):
            for x in (.03, .05): line("twinbook2", f"{nm} c{c} n{n} x{x*100:.0f} mh168 P4", book(cands(W, c, n, x), P=4))
E_ = cands(W14, .9, 168, .04)
for kw in (dict(mh=48), dict(mh=336), dict(sl=.05), dict(sl=.1), dict(frac=.5), dict(delay=1), dict(k=2), dict(P=8), dict(P=2)): line("twinbook2", f"L14 c0.9 n168 x4 {kw}", book(E_, **({"P": 4} | kw)))
