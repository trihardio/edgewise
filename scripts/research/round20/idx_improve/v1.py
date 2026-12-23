from vote import *
S = "11 votes"; f = lambda t, W, **k: fin(W, tag=t, S=S, **k)
for b, M in (("L", 10), ("L", 40), ("L", 100), ("N", 5), ("N", 15), ("N", 30), ("T", 15)): f(f"{b} best {M}, flat, no bills", votes(b, M, size=False), rate=0.)
L, Nn, Tr = votes("L", 40), votes("N", 15), votes("T", 15); L_, N_, T_ = (votes(b, M, size=False) for b, M in (("L", 40), ("N", 15), ("T", 15)))
f("L+N flat, no bills", .5 * L_ + .5 * N_, rate=0.); f("L+N flat", .5 * L_ + .5 * N_); f("L+N sized", .5 * L + .5 * Nn); f("L+N+T flat", (L_ + N_ + T_) / 3); f("L+N+T sized", (L + Nn + Tr) / 3); f("L .4 N .4 T .2 sized", .4 * L + .4 * Nn + .2 * Tr)
W = .5 * L + .5 * Nn
for b in (.003, .005, .02, .03): f(f"L+N sized, band {b}", W, band=b)
for q in (.01, .02, .03): f(f"L+N sized, ignore targets under {q}", W, minw=q)
g = lambda W, x: W * np.minimum(x, 1 / np.maximum(W.sum(1), .01))[:, None]
for x in (1.25, 1.5, 2.): f(f"L+N sized, grossed up x{x}, max 100%", g(W, x))
for c in (.08, .1, .15): f(f"L+N sized, stock at most {c:.0%}", W, smax=c)
f("L+N sized, 2x costs", W, k=2.); f("L+N sized, a day late", W, lag=1); f("L+N votes by plateau", .5 * votes("L", 40, how="plateau") + .5 * votes("N", 15, how="plateau")); f("L+N votes by MAR", .5 * votes("L", 40, how="mar") + .5 * votes("N", 15, how="mar"))
r = f("L+N sized", W); print(years(r))
